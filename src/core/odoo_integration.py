"""
Odoo Integration module for the Personal AI Employee system.
Provides integration with Odoo Community Edition using JSON-RPC API.
"""

import os
import json
import xmlrpc.client
from datetime import datetime
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv
from pathlib import Path

from src.core.logger import Logger
from src.core.file_manager import FileManager


class OdooIntegration:
    """
    Class to handle Odoo Community Edition integration using JSON-RPC API.
    """

    def __init__(self, logger: Logger, file_manager: FileManager):
        load_dotenv()
        self.logger = logger
        self.file_manager = file_manager

        # Odoo connection parameters
        self.url = os.getenv("ODOO_URL", "http://localhost:8069")
        self.db = os.getenv("ODOO_DB", "odoo_db")
        self.username = os.getenv("ODOO_USERNAME")
        self.password = os.getenv("ODOO_PASSWORD")

        # Check if we have required credentials
        if not all([self.username, self.password]):
            self.logger.log_action(
                task_id="odoo_init",
                agent_name="odoo_integration",
                priority="P4",
                risk_level="low",
                action_taken="Odoo integration disabled - no credentials provided",
                approval_status="n/a",
                execution_status="disabled"
            )
            self.enabled = False
            self.uid = None
            print("[ODOO] Disabled: No credentials provided. Set ODOO_USERNAME and ODOO_PASSWORD in .env")
        else:
            self.enabled = True
            self.uid = None
            
            # Setup Odoo common and object proxies
            try:
                self.common = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/common')
                self.models = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/object')

                # Authenticate with timeout handling
                try:
                    self.uid = self.common.authenticate(self.db, self.username, self.password, {})
                    if not self.uid:
                        raise Exception("Authentication failed - invalid username/password or database")
                    print(f"[ODOO] SUCCESS: Authenticated as user ID: {self.uid}")
                    print(f"[ODOO] URL: {self.url}, Database: {self.db}")
                except Exception as auth_error:
                    print(f"[ODOO] ERROR: Authentication failed - {str(auth_error)}")
                    print(f"[ODOO] Troubleshooting:")
                    print(f"[ODOO]   1. Make sure Odoo server is running at {self.url}")
                    print(f"[ODOO]   2. Check if database '{self.db}' exists")
                    print(f"[ODOO]   3. Verify username/password are correct")
                    print(f"[ODOO]   4. Run: python odoo_launcher.py to start Odoo")
                    self.uid = None
                    self.enabled = False
            except Exception as conn_error:
                print(f"[ODOO] ERROR: Connection failed - {str(conn_error)}")
                print(f"[ODOO] Troubleshooting:")
                print(f"[ODOO]   1. Make sure Odoo server is running at {self.url}")
                print(f"[ODOO]   2. Check your network connection")
                print(f"[ODOO]   3. Run: python odoo_launcher.py to start Odoo")
                self.uid = None
                self.enabled = False

    def check_connection(self) -> bool:
        """
        Check if the connection to Odoo is working.
        """
        if not self.enabled or not self.uid:
            return False

        try:
            # Try to read a simple record to verify connection
            result = self.models.execute_kw(
                self.db, self.uid, self.password,
                'res.users', 'read',
                [self.uid], {'fields': ['name']}
            )
            return len(result) > 0
        except Exception as e:
            print(f"Connection check failed: {str(e)}")
            return False

    def create_invoice(self, partner_id: int, lines: List[Dict], reference: str = None) -> Dict[str, Any]:
        """
        Create a customer invoice in Odoo.

        Args:
            partner_id: ID of the customer
            lines: List of invoice lines with product_id, quantity, price_unit
            reference: Optional reference for the invoice

        Returns:
            Dict with invoice creation result
        """
        if not self.enabled or not self.uid:
            return {"status": "disabled", "message": "Odoo integration is disabled - no credentials provided"}

        try:
            # Prepare invoice values
            invoice_vals = {
                'partner_id': partner_id,
                'move_type': 'out_invoice',  # Customer invoice
                'invoice_line_ids': []
            }

            if reference:
                invoice_vals['ref'] = reference

            # Add invoice lines
            for line in lines:
                invoice_line = {
                    'product_id': line.get('product_id'),
                    'quantity': line.get('quantity', 1),
                    'price_unit': line.get('price_unit', 0.0),
                    'name': line.get('name', 'Service')
                }
                invoice_vals['invoice_line_ids'].append([0, 0, invoice_line])

            # Create the invoice
            invoice_id = self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.move', 'create',
                [invoice_vals]
            )

            success_msg = f"Invoice created successfully with ID: {invoice_id}"
            self.logger.log_action(
                task_id="odoo_invoice",
                agent_name="odoo_integration",
                priority="P2",
                risk_level="medium",
                action_taken=success_msg,
                approval_status="n/a",
                execution_status="completed"
            )

            return {
                "status": "success",
                "invoice_id": invoice_id,
                "message": success_msg
            }

        except Exception as e:
            error_msg = f"Failed to create invoice: {str(e)}"
            self.logger.log_action(
                task_id="odoo_invoice",
                agent_name="odoo_integration",
                priority="P1",
                risk_level="high",
                action_taken=error_msg,
                approval_status="n/a",
                execution_status="failed",
                error_code="ODOO_INVOICE_ERROR"
            )
            return {"status": "error", "message": error_msg}

    def search_partner(self, domain: List) -> List[Dict[str, Any]]:
        """
        Search for partners (customers/vendors) in Odoo.

        Args:
            domain: Search domain to filter partners

        Returns:
            List of partner records
        """
        if not self.enabled or not self.uid:
            return []

        try:
            partner_ids = self.models.execute_kw(
                self.db, self.uid, self.password,
                'res.partner', 'search',
                [domain]
            )

            if not partner_ids:
                return []

            # Read partner details
            partners = self.models.execute_kw(
                self.db, self.uid, self.password,
                'res.partner', 'read',
                [partner_ids], {'fields': ['name', 'email', 'phone', 'is_company', 'customer_rank', 'supplier_rank']}
            )

            return partners

        except Exception as e:
            error_msg = f"Failed to search partners: {str(e)}"
            self.logger.log_action(
                task_id="odoo_partner_search",
                agent_name="odoo_integration",
                priority="P2",
                risk_level="medium",
                action_taken=error_msg,
                approval_status="n/a",
                execution_status="failed",
                error_code="ODOO_PARTNER_SEARCH_ERROR"
            )
            return []

    def search_products(self, domain: List) -> List[Dict[str, Any]]:
        """
        Search for products in Odoo.

        Args:
            domain: Search domain to filter products

        Returns:
            List of product records
        """
        if not self.enabled or not self.uid:
            return []

        try:
            product_ids = self.models.execute_kw(
                self.db, self.uid, self.password,
                'product.product', 'search',
                [domain]
            )

            if not product_ids:
                return []

            # Read product details
            products = self.models.execute_kw(
                self.db, self.uid, self.password,
                'product.product', 'read',
                [product_ids], {'fields': ['name', 'list_price', 'standard_price', 'type', 'uom_id']}
            )

            return products

        except Exception as e:
            error_msg = f"Failed to search products: {str(e)}"
            self.logger.log_action(
                task_id="odoo_product_search",
                agent_name="odoo_integration",
                priority="P2",
                risk_level="medium",
                action_taken=error_msg,
                approval_status="n/a",
                execution_status="failed",
                error_code="ODOO_PRODUCT_SEARCH_ERROR"
            )
            return []

    def get_account_moves(self, domain: List = None, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Get account moves (invoices, payments, etc.) from Odoo.

        Args:
            domain: Optional search domain to filter moves
            limit: Limit number of records returned

        Returns:
            List of account move records
        """
        if not domain:
            domain = []

        if not self.enabled or not self.uid:
            return []

        try:
            # Search for account moves
            move_ids = self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.move', 'search',
                [domain], {'limit': limit}
            )

            if not move_ids:
                return []

            # Read move details
            moves = self.models.execute_kw(
                self.db, self.uid, self.password,
                'account.move', 'read',
                [move_ids], {
                    'fields': [
                        'name', 'ref', 'date', 'move_type', 'amount_total',
                        'state', 'partner_id', 'invoice_date'
                    ]
                }
            )

            return moves

        except Exception as e:
            error_msg = f"Failed to get account moves: {str(e)}"
            self.logger.log_action(
                task_id="odoo_moves",
                agent_name="odoo_integration",
                priority="P2",
                risk_level="medium",
                action_taken=error_msg,
                approval_status="n/a",
                execution_status="failed",
                error_code="ODOO_MOVES_ERROR"
            )
            return []

    def create_sales_order(self, partner_id: int, lines: List[Dict], reference: str = None) -> Dict[str, Any]:
        """
        Create a sales order in Odoo.

        Args:
            partner_id: ID of the customer
            lines: List of order lines with product_id, product_uom_qty, price_unit
            reference: Optional reference for the sales order

        Returns:
            Dict with sales order creation result
        """
        if not self.enabled or not self.uid:
            return {"status": "disabled", "message": "Odoo integration is disabled - no credentials provided"}

        try:
            # Prepare sales order values
            order_vals = {
                'partner_id': partner_id,
                'order_line': []
            }

            if reference:
                order_vals['client_order_ref'] = reference

            # Add order lines
            for line in lines:
                order_line = {
                    'product_id': line.get('product_id'),
                    'product_uom_qty': line.get('product_uom_qty', 1),
                    'price_unit': line.get('price_unit', 0.0),
                    'name': line.get('name', 'Service')
                }
                order_vals['order_line'].append([0, 0, order_line])

            # Create the sales order
            order_id = self.models.execute_kw(
                self.db, self.uid, self.password,
                'sale.order', 'create',
                [order_vals]
            )

            # Confirm the order
            self.models.execute_kw(
                self.db, self.uid, self.password,
                'sale.order', 'action_confirm',
                [order_id]
            )

            success_msg = f"Sales order created and confirmed successfully with ID: {order_id}"
            self.logger.log_action(
                task_id="odoo_sales_order",
                agent_name="odoo_integration",
                priority="P2",
                risk_level="medium",
                action_taken=success_msg,
                approval_status="n/a",
                execution_status="completed"
            )

            return {
                "status": "success",
                "order_id": order_id,
                "message": success_msg
            }

        except Exception as e:
            error_msg = f"Failed to create sales order: {str(e)}"
            self.logger.log_action(
                task_id="odoo_sales_order",
                agent_name="odoo_integration",
                priority="P1",
                risk_level="high",
                action_taken=error_msg,
                approval_status="n/a",
                execution_status="failed",
                error_code="ODOO_SALES_ORDER_ERROR"
            )
            return {"status": "error", "message": error_msg}

    def get_financial_summary(self, start_date: str = None, end_date: str = None) -> Dict[str, Any]:
        """
        Get financial summary from Odoo.

        Args:
            start_date: Start date for the period (format: YYYY-MM-DD)
            end_date: End date for the period (format: YYYY-MM-DD)

        Returns:
            Dict with financial summary
        """
        if not self.enabled or not self.uid:
            return {"status": "disabled", "message": "Odoo integration is disabled - no credentials provided"}

        try:
            # Default to current month if no dates provided
            if not start_date or not end_date:
                from datetime import date
                import calendar
                today = date.today()
                start_date = f"{today.year}-{today.month:02d}-01"
                last_day = calendar.monthrange(today.year, today.month)[1]
                end_date = f"{today.year}-{today.month:02d}-{last_day:02d}"

            # Search for invoices in the date range
            invoice_domain = [
                ('date', '>=', start_date),
                ('date', '<=', end_date),
                ('state', 'in', ['posted', 'paid'])
            ]

            invoices = self.get_account_moves(invoice_domain)

            # Calculate totals
            total_revenue = sum(inv.get('amount_total', 0) for inv in invoices if inv.get('move_type') == 'out_invoice')
            total_expenses = sum(inv.get('amount_total', 0) for inv in invoices if inv.get('move_type') == 'in_invoice')

            summary = {
                "period_start": start_date,
                "period_end": end_date,
                "total_revenue": total_revenue,
                "total_expenses": total_expenses,
                "net_income": total_revenue - total_expenses,
                "invoice_count": len(invoices)
            }

            return {
                "status": "success",
                "summary": summary
            }

        except Exception as e:
            error_msg = f"Failed to get financial summary: {str(e)}"
            self.logger.log_action(
                task_id="odoo_financial_summary",
                agent_name="odoo_integration",
                priority="P2",
                risk_level="medium",
                action_taken=error_msg,
                approval_status="n/a",
                execution_status="failed",
                error_code="ODOO_FINANCIAL_SUMMARY_ERROR"
            )
            return {"status": "error", "message": error_msg}


def create_odoo_integration_with_approval(partner_id: int, lines: List[Dict], reference: str = None) -> str:
    """
    Direct function to create an Odoo invoice approval request.
    """
    import yaml
    from src.core.logger import Logger
    from src.core.file_manager import FileManager

    logger = Logger()
    file_manager = FileManager()

    # Create approval request content
    approval_data = {
        'type': 'approval_request',
        'action': 'odoo_invoice',
        'partner_id': partner_id,
        'lines': lines,
        'reference': reference,
        'created': datetime.now().isoformat(),
        'requires_approval': True
    }

    content = f"""---
{yaml.dump(approval_data, default_flow_style=False)}
---

# Odoo Invoice Approval Request

## Invoice Details
- **Partner ID**: {partner_id}
- **Reference**: {reference or 'N/A'}
- **Created**: {datetime.now().isoformat()}

## Invoice Lines
"""
    for i, line in enumerate(lines):
        content += f"- Line {i+1}: {line.get('name', 'Service')} - Qty: {line.get('quantity', 1)}, Price: {line.get('price_unit', 0.0)}\n"

    content += """## Action Required
Move this file to the **/Approved** folder to create the invoice in Odoo, or to **/Rejected** to cancel.

To approve and create this invoice in Odoo, simply move this file to the `/Approved` folder in your Obsidian vault.
"""

    # Save the approval request to the Pending_Approval folder
    approval_file = file_manager.create_approval_file(
        content=content,
        task_id=f"odoo_invoice_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        file_type="odoo_approval"
    )

    return approval_file