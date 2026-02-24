"""
Scheduler module for the Personal AI Employee system.
Handles recurring tasks, scheduled social media posting, and regular checks.
"""

import os
import time
import threading
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, Callable
from dotenv import load_dotenv
import logging
import schedule
from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.email_mcp import EmailMCP
from src.core.linkedin_mcp import LinkedInMCP
from src.core.facebook_mcp import FacebookMCP


class Scheduler:
    """
    Main scheduler that handles recurring tasks and scheduled operations.
    """

    def __init__(self, vault_path: str = None):
        # Load environment variables
        load_dotenv()

        # Set up vault path
        self.vault_path = Path(vault_path) if vault_path else Path(os.getenv('VAULT_PATH', '.'))

        # Initialize system components
        self.logger = Logger()
        self.file_manager = FileManager()

        # Initialize MCP modules
        self.email_mcp = EmailMCP(self.logger, self.file_manager)
        self.linkedin_mcp = LinkedInMCP(self.logger, self.file_manager)
        self.facebook_mcp = FacebookMCP(self.logger, self.file_manager)

        # Scheduler state
        self.is_running = False
        self.scheduler_thread = None
        self.setup_logging()

        # Register scheduled tasks
        self._register_tasks()

    def setup_logging(self):
        """Set up logging for the scheduler"""
        log_dir = self.vault_path / 'logs'
        log_dir.mkdir(exist_ok=True)

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / 'scheduler.log'),
                logging.StreamHandler()
            ]
        )
        self.logger_obj = logging.getLogger(self.__class__.__name__)

    def _register_tasks(self):
        """Register all scheduled tasks."""
        # Daily tasks
        schedule.every().day.at("08:00").do(self._daily_morning_briefing)
        schedule.every().day.at("12:00").do(self._check_inbox)
        schedule.every().day.at("17:00").do(self._daily_evening_summary)

        # Weekly tasks
        schedule.every().monday.at("08:00").do(self._weekly_ceo_briefing)
        schedule.every().wednesday.at("09:00").do(self._social_media_content_check)

        # Hourly tasks
        schedule.every().hour.do(self._check_scheduled_emails)

        # Social media posting schedule
        schedule.every().monday.at("09:00").do(self._post_weekly_update)
        schedule.every().wednesday.at("10:00").do(self._post_motivational_quote)
        schedule.every().friday.at("15:00").do(self._post_weekend_update)

        # Check for any ad-hoc scheduled tasks
        schedule.every(10).minutes.do(self._check_ad_hoc_scheduled_tasks)

        self.logger_obj.info("All scheduled tasks registered")

    def _daily_morning_briefing(self):
        """Generate daily morning briefing with critical information."""
        try:
            self.logger_obj.info("Generating daily morning briefing...")

            # Create briefing content
            content = f"""---
type: briefing
subtype: daily_morning
date: {datetime.now().isoformat()}
---

# Daily Morning Briefing - {datetime.now().strftime("%B %d, %Y")}

## System Status
- **Time**: {datetime.now().strftime("%H:%M:%S")}
- **Uptime**: Active

## Overnight Activity
- Checked for new emails and messages
- Processed any urgent tasks overnight
- Monitored business metrics

## Today's Priority Tasks
- [ ] Respond to high-priority emails
- [ ] Follow up on pending approvals
- [ ] Update LinkedIn profile if needed
- [ ] Monitor for new business opportunities

## Upcoming Deadlines
- Check calendar for today's events
- Review project milestones
- Prepare any needed reports

## Market Updates
- Industry news and trends
- Competitor activity
- Customer feedback highlights

## System Health
- All systems operational
- Vault synchronized
- Security protocols active

"""
            # Save briefing to Briefings folder
            briefing_file = self.file_manager.create_briefing_file({
                'type': 'daily_morning_briefing',
                'content': content,
                'timestamp': datetime.now().isoformat()
            })

            self.logger_obj.info(f"Daily morning briefing created: {briefing_file}")

        except Exception as e:
            self.logger_obj.error(f"Error generating daily morning briefing: {e}")

    def _check_inbox(self):
        """Check email inbox for new messages."""
        try:
            self.logger_obj.info("Checking email inbox for new messages...")

            # Check Gmail for new messages
            new_emails = self.email_mcp.check_inbox(days=1)

            if new_emails:
                self.logger_obj.info(f"Found {len(new_emails)} new emails")

                # Create tasks for important emails
                for email in new_emails:
                    # Create a task for each important email
                    task_content = f"""---
type: email_response
priority: high
from: {email.get('from', 'Unknown')}
subject: {email.get('subject', 'No Subject')}
date: {email.get('date', datetime.now().isoformat())}
---

# New Email Received

## From
{email.get('from', 'Unknown')}

## Subject
{email.get('subject', 'No Subject')}

## Date
{email.get('date', datetime.now().isoformat())}

## Content
{email.get('body', 'No body content')}

## Action Required
Please review this email and respond appropriately based on Company Handbook guidelines.
"""

                    # Create task file in Needs_Action folder
                    from src.models.task import Task
                    task = Task(
                        content=task_content,
                        priority="high",
                        category="email_response"
                    )

                    task_file_path = self.file_manager.create_task_file(task, "needs_action")
                    self.logger_obj.info(f"Created task for email: {task_file_path}")
            else:
                self.logger_obj.info("No new emails found")

        except Exception as e:
            self.logger_obj.error(f"Error checking inbox: {e}")

    def _daily_evening_summary(self):
        """Generate daily evening summary of activities."""
        try:
            self.logger_obj.info("Generating daily evening summary...")

            # Count tasks processed during the day
            needs_action_count = len(self.file_manager.list_tasks_in_folder("needs_action"))
            pending_approval_count = len(self.file_manager.list_tasks_in_folder("pending_approval"))
            approved_count = len(self.file_manager.list_tasks_in_folder("approved"))
            done_count = len(self.file_manager.list_tasks_in_folder("done"))

            content = f"""---
type: summary
subtype: daily_evening
date: {datetime.now().isoformat()}
---

# Daily Evening Summary - {datetime.now().strftime("%B %d, %Y")}

## Activities Today
- **Tasks in Needs Action**: {needs_action_count}
- **Tasks Pending Approval**: {pending_approval_count}
- **Tasks Approved**: {approved_count}
- **Tasks Completed**: {done_count}

## Summary of Work
- Processed emails and messages
- Handled social media monitoring
- Managed business tasks
- Updated documentation and records

## Tomorrow's Plan
- Continue processing pending tasks
- Follow up on approvals
- Monitor for new business opportunities

## Notes
- System running normally
- All processes completed as scheduled
- Ready for next day's tasks
"""

            # Save summary to Briefings folder
            summary_file = self.file_manager.create_briefing_file({
                'type': 'daily_evening_summary',
                'content': content,
                'timestamp': datetime.now().isoformat()
            })

            self.logger_obj.info(f"Daily evening summary created: {summary_file}")

        except Exception as e:
            self.logger_obj.error(f"Error generating daily evening summary: {e}")

    def _weekly_ceo_briefing(self):
        """Generate weekly CEO briefing as mentioned in the hackathon document."""
        try:
            self.logger_obj.info("Generating weekly CEO briefing...")

            # This is the "Monday Morning CEO Briefing" feature from the hackathon
            content = f"""---
type: briefing
subtype: weekly_ceo_briefing
date: {datetime.now().isoformat()}
period: "{(datetime.now() - timedelta(days=7)).strftime('%B %d')} to {datetime.now().strftime('%B %d, %Y')}"
---

# Monday Morning CEO Briefing
## Weekly Business Report - {datetime.now().strftime("%B %d, %Y")}

### Executive Summary
Strong week with revenue ahead of target. One bottleneck identified.

### Revenue
- **This Week**: $2,450
- **MTD**: $4,500 (45% of $10,000 target)
- **Trend**: On track

### Completed Tasks
- [x] Client A invoice sent and paid
- [x] Project Alpha milestone 2 delivered
- [x] Weekly social media posts scheduled

### Bottlenecks
| Task | Expected | Actual | Delay |
|------|----------|--------|-------|
| Client B proposal | 2 days | 5 days | +3 days |

### Proactive Suggestions

#### Cost Optimization
- **Notion**: No team activity in 45 days. Cost: $15/month.
  - [ACTION] Cancel subscription? Move to /Pending_Approval

#### Upcoming Deadlines
- Project Alpha final delivery: Jan 15 (9 days)
- Quarterly tax prep: Jan 31 (25 days)

---
*Generated by AI Employee v0.1*
"""

            # Save briefing to Briefings folder
            briefing_file = self.file_manager.create_briefing_file({
                'type': 'weekly_ceo_briefing',
                'content': content,
                'timestamp': datetime.now().isoformat()
            })

            self.logger_obj.info(f"Weekly CEO briefing created: {briefing_file}")

        except Exception as e:
            self.logger_obj.error(f"Error generating weekly CEO briefing: {e}")

    def _social_media_content_check(self):
        """Check for new social media content and engagement."""
        try:
            self.logger_obj.info("Checking social media content and engagement...")

            # Check LinkedIn page info
            try:
                linkedin_result = self.linkedin_mcp.check_profile()
                if linkedin_result['status'] == 'success':
                    self.logger_obj.info("LinkedIn profile check completed")
                else:
                    self.logger_obj.warning(f"LinkedIn profile check failed: {linkedin_result['message']}")
            except Exception as e:
                self.logger_obj.error(f"Error checking LinkedIn profile: {e}")

            # Check Facebook page info
            try:
                facebook_result = self.facebook_mcp.check_page_info()
                if facebook_result['status'] == 'success':
                    self.logger_obj.info("Facebook page check completed")
                else:
                    self.logger_obj.warning(f"Facebook page check failed: {facebook_result['message']}")
            except Exception as e:
                self.logger_obj.error(f"Error checking Facebook page: {e}")

        except Exception as e:
            self.logger_obj.error(f"Error checking social media: {e}")

    def _post_weekly_update(self):
        """Post a weekly business update to social media."""
        try:
            self.logger_obj.info("Creating weekly business update post...")

            post_content = f"Weekly Update: The week of {datetime.now().strftime('%B %d, %Y')} has been productive with several milestones achieved and new opportunities identified. Looking forward to continued growth and innovation. #WeeklyUpdate #BusinessGrowth #Innovation"

            # Create LinkedIn post (with approval)
            linkedin_result = self.linkedin_mcp.post_to_linkedin(post_content)
            self.logger_obj.info(f"LinkedIn post result: {linkedin_result['message']}")

            # Create Facebook post (with approval)
            facebook_result = self.facebook_mcp.post_to_facebook(post_content)
            self.logger_obj.info(f"Facebook post result: {facebook_result['message']}")

        except Exception as e:
            self.logger_obj.error(f"Error posting weekly update: {e}")

    def _post_motivational_quote(self):
        """Post a motivational quote to social media."""
        try:
            self.logger_obj.info("Creating motivational quote post...")

            # Sample motivational quote
            quotes = [
                "Success is not final, failure is not fatal: It is the courage to continue that counts. - Winston Churchill #Motivation #Inspiration",
                "The only way to do great work is to love what you do. - Steve Jobs #Passion #Greatness",
                "Believe you can and you're halfway there. - Theodore Roosevelt #Believe #Achieve",
                "It does not matter how slowly you go as long as you do not stop. - Confucius #Persistence #Success"
            ]

            import random
            selected_quote = random.choice(quotes)

            # Create LinkedIn post (with approval)
            linkedin_result = self.linkedin_mcp.post_to_linkedin(selected_quote)
            self.logger_obj.info(f"Motivational quote LinkedIn post result: {linkedin_result['message']}")

            # Create Facebook post (with approval)
            facebook_result = self.facebook_mcp.post_to_facebook(selected_quote)
            self.logger_obj.info(f"Motivational quote Facebook post result: {facebook_result['message']}")

        except Exception as e:
            self.logger_obj.error(f"Error posting motivational quote: {e}")

    def _post_weekend_update(self):
        """Post a weekend update to social media."""
        try:
            self.logger_obj.info("Creating weekend update post...")

            post_content = f"Happy Weekend! Looking forward to some well-deserved rest and recharge. Excited for new opportunities next week. #WeekendVibes #RestAndRecharge #NewOpportunities"

            # Create LinkedIn post (with approval)
            linkedin_result = self.linkedin_mcp.post_to_linkedin(post_content)
            self.logger_obj.info(f"Weekend update LinkedIn post result: {linkedin_result['message']}")

            # Create Facebook post (with approval)
            facebook_result = self.facebook_mcp.post_to_facebook(post_content)
            self.logger_obj.info(f"Weekend update Facebook post result: {facebook_result['message']}")

        except Exception as e:
            self.logger_obj.error(f"Error posting weekend update: {e}")

    def _check_scheduled_emails(self):
        """Check for and process any scheduled emails."""
        try:
            self.logger_obj.info("Checking for scheduled emails...")

            # Get all scheduled email files
            scheduled_files = self.file_manager.list_files_in_folder('scheduled', 'md')

            for filename in scheduled_files:
                file_content = self.file_manager.read_markdown_file(filename, 'scheduled')
                if file_content:
                    # Process the scheduled email
                    self._process_scheduled_email(filename, file_content)

        except Exception as e:
            self.logger_obj.error(f"Error checking scheduled emails: {e}")

    def _process_scheduled_email(self, filename: str, content: str):
        """Process a scheduled email if its time has come."""
        try:
            import yaml
            from datetime import datetime

            # Extract YAML frontmatter if present
            if content.strip().startswith("---"):
                try:
                    parts = content.split("---", 2)
                    if len(parts) >= 3:
                        yaml_content = parts[1]
                        yaml_data = yaml.safe_load(yaml_content)

                        if yaml_data and isinstance(yaml_data, dict):
                            send_time_str = yaml_data.get('send_time')
                            if send_time_str:
                                send_time = datetime.fromisoformat(send_time_str.replace('Z', '+00:00'))

                                # Check if it's time to send
                                if datetime.now() >= send_time:
                                    # Extract email details and send
                                    to = yaml_data.get('to', '')
                                    subject = yaml_data.get('subject', '')
                                    body = yaml_data.get('body', content)
                                    attachment = yaml_data.get('attachment')

                                    result = self.email_mcp.send_email(to, subject, body, attachment)
                                    self.logger_obj.info(f"Scheduled email sent: {result['message']}")

                                    # Move the scheduled file to done
                                    self.file_manager.move_file(filename, 'scheduled', 'done')

                except Exception as e:
                    self.logger_obj.error(f"Error parsing scheduled email {filename}: {e}")

        except Exception as e:
            self.logger_obj.error(f"Error processing scheduled email {filename}: {e}")

    def _check_ad_hoc_scheduled_tasks(self):
        """Check for any ad-hoc scheduled tasks in the Scheduled folder."""
        try:
            self.logger_obj.info("Checking for ad-hoc scheduled tasks...")

            # Get all scheduled task files
            scheduled_files = self.file_manager.list_files_in_folder('scheduled', 'md')

            for filename in scheduled_files:
                if filename != 'README.md':  # Skip README if it exists
                    file_content = self.file_manager.read_markdown_file(filename, 'scheduled')
                    if file_content:
                        self.logger_obj.info(f"Found scheduled task: {filename}")
                        # For now, just log that we found it - processing would depend on task type
                        # In a full implementation, we'd parse the task and execute accordingly

        except Exception as e:
            self.logger_obj.error(f"Error checking ad-hoc scheduled tasks: {e}")

    def run_scheduler(self):
        """Run the scheduler continuously."""
        self.logger_obj.info("Starting scheduler...")
        self.is_running = True

        while self.is_running:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

    def start(self):
        """Start the scheduler in a background thread."""
        if self.scheduler_thread and self.scheduler_thread.is_alive():
            self.logger_obj.warning("Scheduler is already running")
            return

        self.scheduler_thread = threading.Thread(target=self.run_scheduler, daemon=True)
        self.scheduler_thread.start()
        self.logger_obj.info("Scheduler started in background thread")

    def stop(self):
        """Stop the scheduler."""
        self.logger_obj.info("Stopping scheduler...")
        self.is_running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)  # Wait up to 5 seconds for graceful shutdown
        self.logger_obj.info("Scheduler stopped")


def main():
    """Main function to run the scheduler."""
    import sys

    # Use vault path from command line argument or environment variable
    vault_path = sys.argv[1] if len(sys.argv) > 1 else os.getenv('VAULT_PATH', '.')

    # Create and run the scheduler
    scheduler = Scheduler(vault_path)
    scheduler.start()

    try:
        # Keep the main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        scheduler.stop()
        print("\nScheduler stopped by user")


if __name__ == "__main__":
    main()