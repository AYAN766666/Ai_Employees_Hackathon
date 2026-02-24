"""
Email MCP (Model Context Protocol) server for Claude Code
Implements email sending capabilities with approval workflow
"""

import os
import smtplib
import ssl
import imaplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import Optional, Dict, Any
import yaml
from datetime import datetime, timedelta
from dotenv import load_dotenv
from pathlib import Path
import json
import email as em
from src.core.logger import Logger
from src.core.file_manager import FileManager


class EmailMCP:
    def __init__(self, logger: Logger, file_manager: FileManager):
        load_dotenv()
        self.logger = logger
        self.file_manager = file_manager
        self.gmail_address = os.getenv("GMAIL_ADDRESS")
        self.gmail_app_password = os.getenv("GMAIL_APP_PASSWORD")

        # Check if credentials are available
        if not self.gmail_address or not self.gmail_app_password:
            self.enabled = False
            self.logger.log_action(
                task_id="email_init",
                agent_name="email_mcp",
                priority="P4",
                risk_level="low",
                action_taken="Email MCP disabled - no Gmail credentials provided",
                approval_status="n/a",
                execution_status="disabled"
            )
        else:
            self.enabled = True
            self.logger.log_action(
                task_id="email_init",
                agent_name="email_mcp",
                priority="P3",
                risk_level="low",
                action_taken="Email MCP enabled - Gmail configured",
                approval_status="n/a",
                execution_status="enabled"
            )

    def send_email(self, to: str, subject: str, body: str, attachment_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Send an email with approval workflow
        """
        try:
            # Create a unique task ID for this email
            task_id = f"email_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{hash(to+subject) % 10000}"

            # Create approval request if needed (for security)
            approval_needed = self._requires_approval(to, subject, body)

            if approval_needed:
                # Create approval request file instead of sending directly
                approval_file = self._create_approval_request(task_id, to, subject, body, attachment_path)
                return {
                    "status": "pending_approval",
                    "message": f"Email requires approval. Approval request created: {approval_file}",
                    "task_id": task_id
                }
            else:
                # Send directly without approval
                result = self._send_email_direct(to, subject, body, attachment_path)
                return result

        except Exception as e:
            error_msg = f"Error sending email: {str(e)}"
            self.logger.log_action(
                task_id="email_send",
                agent_name="email_mcp",
                priority="P1",
                risk_level="high",
                action_taken=error_msg,
                approval_status="n/a",
                execution_status="failed",
                error_code="EMAIL_SEND_ERROR"
            )
            return {"status": "error", "message": error_msg}

    def _requires_approval(self, to: str, subject: str, body: str) -> bool:
        """
        Determine if an email requires approval based on risk factors
        """
        # Check for large amounts mentioned in body (potential payment requests)
        import re
        amount_pattern = r'\$?([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?)(?:\s*(?:USD|EUR|GBP|dollar|dollars|euro|euros|pound|pounds))?'
        amounts = re.findall(amount_pattern, body)

        for amount in amounts:
            # Clean the amount string and convert to number
            clean_amount = float(amount.replace(',', ''))
            if clean_amount > 100:  # Require approval for amounts over $100
                return True

        # Check if recipient is not in known contacts (if we had a contacts system)
        # For now, we'll require approval for new recipients
        # In a real system, we'd check against a contacts database

        # Check for keywords that indicate sensitive content
        sensitive_keywords = ['payment', 'invoice', 'payment request', 'urgent payment', 'transfer', 'wire transfer']
        body_lower = body.lower()
        for keyword in sensitive_keywords:
            if keyword in body_lower:
                return True

        # Default: require approval for any email to be safe
        return True

    def _create_approval_request(self, task_id: str, to: str, subject: str, body: str, attachment_path: Optional[str] = None) -> str:
        """
        Create an approval request file for the email
        """
        # Create YAML frontmatter with email details
        approval_data = {
            'type': 'approval_request',
            'action': 'send_email',
            'task_id': task_id,
            'to': to,
            'subject': subject,
            'created': datetime.now().isoformat(),
            'requires_approval': True
        }

        if attachment_path:
            approval_data['attachment'] = attachment_path

        # Create the approval request content
        content = f"""---
{yaml.dump(approval_data, default_flow_style=False)}
---

# Email Approval Request

## Email Details
- **To**: {to}
- **Subject**: {subject}
- **Created**: {datetime.now().isoformat()}

## Email Body
{body}

## Action Required
Move this file to the **/Approved** folder to send the email, or to **/Rejected** to cancel.

To approve and send this email, simply move this file to the `/Approved` folder in your Obsidian vault.
"""

        # Save the approval request to the Pending_Approval folder
        approval_file = self.file_manager.create_approval_file(
            content=content,
            task_id=task_id,
            file_type="email_approval"
        )

        return approval_file

    def _send_email_direct(self, to: str, subject: str, body: str, attachment_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Send an email directly without approval
        """
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.gmail_address
            msg['To'] = to
            msg['Subject'] = subject

            # Add body to email
            msg.attach(MIMEText(body, 'plain'))

            # Add attachment if provided
            if attachment_path and Path(attachment_path).exists():
                with open(attachment_path, "rb") as attachment:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(attachment.read())

                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename= {Path(attachment_path).name}',
                )

                msg.attach(part)

            # Create secure connection and send email
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context) as server:
                server.login(self.gmail_address, self.gmail_app_password)
                server.sendmail(self.gmail_address, to, msg.as_string())

            success_msg = f"Email sent successfully to {to}"
            self.logger.log_action(
                task_id="email_send",
                agent_name="email_mcp",
                priority="P3",
                risk_level="low",
                action_taken=success_msg,
                approval_status="n/a",
                execution_status="completed"
            )

            return {"status": "success", "message": success_msg}

        except Exception as e:
            error_msg = f"Failed to send email: {str(e)}"
            self.logger.log_action(
                task_id="email_send",
                agent_name="email_mcp",
                priority="P1",
                risk_level="high",
                action_taken=error_msg,
                approval_status="n/a",
                execution_status="failed",
                error_code="EMAIL_SEND_ERROR"
            )
            return {"status": "error", "message": error_msg}

    def check_inbox(self, days: int = 1) -> list:
        """
        Check Gmail inbox for new messages
        """
        try:
            # Connect to Gmail IMAP server
            mail = imaplib.IMAP4_SSL('imap.gmail.com')
            mail.login(self.gmail_address, self.gmail_app_password)

            # Select inbox
            mail.select('inbox')

            # Search for unread emails in the last N days
            from_date = (datetime.now().date() - timedelta(days=days)).strftime("%d-%b-%Y")
            status, messages = mail.search(None, f'(UNSEEN SINCE {from_date})')

            email_list = []
            if status == 'OK':
                for num in messages[0].split():
                    status, msg_data = mail.fetch(num, '(RFC822)')
                    for response_part in msg_data:
                        if isinstance(response_part, tuple):
                            msg = em.message_from_bytes(response_part[1])
                            email_info = {
                                'id': num.decode(),
                                'subject': msg['subject'],
                                'from': msg['from'],
                                'date': msg['date'],
                                'body': self._get_email_body(msg)
                            }
                            email_list.append(email_info)

            mail.close()
            mail.logout()

            return email_list

        except Exception as e:
            error_msg = f"Error checking inbox: {str(e)}"
            self.logger.log_action(
                task_id="inbox_check",
                agent_name="email_mcp",
                priority="P2",
                risk_level="medium",
                action_taken=error_msg,
                approval_status="n/a",
                execution_status="failed",
                error_code="INBOX_CHECK_ERROR"
            )
            return []

    def _get_email_body(self, msg) -> str:
        """
        Extract body from email message
        """
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    return part.get_payload(decode=True).decode()
        else:
            return msg.get_payload(decode=True).decode()

    def schedule_email(self, to: str, subject: str, body: str, send_time: datetime, attachment_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Schedule an email to be sent at a later time
        """
        try:
            # Create a scheduled email task
            scheduled_data = {
                'type': 'scheduled_email',
                'to': to,
                'subject': subject,
                'body': body,
                'send_time': send_time.isoformat(),
                'created': datetime.now().isoformat(),
                'status': 'scheduled'
            }

            if attachment_path:
                scheduled_data['attachment'] = attachment_path

            content = f"""---
{yaml.dump(scheduled_data, default_flow_style=False)}
---

# Scheduled Email

This email is scheduled to be sent at {send_time.isoformat()}.

## Email Details
- **To**: {to}
- **Subject**: {subject}
- **Scheduled Time**: {send_time.isoformat()}

## Email Body
{body}
"""

            # Save to scheduled folder for later processing
            scheduled_file = self.file_manager.create_scheduled_file(
                content=content,
                task_id=f"schedule_{send_time.strftime('%Y%m%d_%H%M%S')}_{hash(to+subject) % 10000}"
            )

            success_msg = f"Email scheduled successfully for {send_time.isoformat()}"
            self.logger.log_action(
                task_id="email_schedule",
                agent_name="email_mcp",
                priority="P3",
                risk_level="low",
                action_taken=success_msg,
                approval_status="n/a",
                execution_status="completed"
            )

            return {"status": "success", "message": success_msg, "scheduled_file": scheduled_file}

        except Exception as e:
            error_msg = f"Failed to schedule email: {str(e)}"
            self.logger.log_action(
                task_id="email_schedule",
                agent_name="email_mcp",
                priority="P1",
                risk_level="high",
                action_taken=error_msg,
                approval_status="n/a",
                execution_status="failed",
                error_code="EMAIL_SCHEDULE_ERROR"
            )
            return {"status": "error", "message": error_msg}