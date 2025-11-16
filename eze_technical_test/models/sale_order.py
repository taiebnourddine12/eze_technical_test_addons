from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError

from odoo import models, fields, api, _


class SaleOrder(models.Model):
    _inherit = "sale.order"

    last_open_delivery_date = fields.Date(
        string="Last Open Delivery",
        compute="_compute_last_open_delivery_date",
        store=True,
        help="Most recent scheduled date among pickings that are neither done nor cancelled."
    )

    is_old_delivery = fields.Boolean(
        string="Is Old Delivery",
        compute="_compute_is_old_delivery",
        store=True,
        help="True if the last open delivery is older than 12 months."
    )

    requires_approval = fields.Boolean(
        string='Requires Approval',
        default=True,
        copy=False,
        help="This sale order requires approval before confirmation"
    )
    is_approved = fields.Boolean(
        string='Approved',
        default=False,
        copy=False,
        help="Indicates if the sale order has been approved"
    )
    approved_by = fields.Many2one(
        'res.users',
        string='Approved By',
        readonly=True
    )

    # ---------------------------------------------------------------------------------------------------------
    # COMPUTE METHODS
    # ---------------------------------------------------------------------------------------------------------

    @api.depends('picking_ids', 'picking_ids.scheduled_date', 'picking_ids.state')
    def _compute_last_open_delivery_date(self):
        for order in self:
            open_pickings = order.picking_ids.filtered(
                lambda p: p.state not in ('done', 'cancel') and p.scheduled_date
            )
            if open_pickings:
                last_date = max(open_pickings.mapped('scheduled_date'))
                order.last_open_delivery_date = last_date.date()
            else:
                order.last_open_delivery_date = False

    @api.depends('last_open_delivery_date')
    def _compute_is_old_delivery(self):
        today = fields.Date.today()
        for order in self:
            if order.last_open_delivery_date:
                delta = relativedelta(today, order.last_open_delivery_date)
                order.is_old_delivery = (delta.years > 0) or (delta.years == 0 and delta.months >= 12)
            else:
                order.is_old_delivery = False

    # ---------------------------------------------------------------------------------------------------------
    # ACTION METHODS
    # ---------------------------------------------------------------------------------------------------------

    def action_approve(self):
        """Approve the sale order"""
        if not self.env.user.has_group('eze_technical_test.group_sale_approver'):
            raise UserError(_("You don't have permission to approve sale orders."))

        self.write({
            'is_approved': True,
            'requires_approval': False,
            'approved_by': self.env.user.id,
        })

        # Create activity to notify sales person that SO is approved
        if self.user_id:
            self.activity_schedule(
                act_type_xmlid='mail.mail_activity_data_todo',
                summary=_('Sale Order Approved'),
                note=_('Sale Order %s has been approved and is ready for confirmation.') % self.name,
                user_id=self.user_id.id
            )

        return True

    def action_confirm(self):
        """Override confirm action to check approval"""
        for order in self:
            if order.requires_approval and not order.is_approved:
                raise UserError(_(
                    "You cannot confirm sale order %s because it hasn't been approved yet. "
                    "Please contact a Sale Approver."
                ) % order.name)

        return super().action_confirm()

    def _create_approval_activity(self):
        """Create approval activity for sales person"""
        if self.user_id and self.requires_approval:
            self.activity_schedule(
                act_type_xmlid='mail.mail_activity_data_todo',
                summary=_('Sale Order Requires Approval'),
                note=_('Sale Order %s requires approval before confirmation.') % self.name,
                user_id=self.user_id.id
            )

    # ---------------------------------------------------------------------------------------------------------
    # CRUD METHODS
    # ---------------------------------------------------------------------------------------------------------

    @api.model_create_multi
    def create(self, vals_list):
        res = super().create(vals_list)
        for sale in res:
            sale._create_approval_activity()
        return res

    def write(self, vals):
        res = super().write(vals)
        # If requires_approval is set to True and not approved, create activity
        if 'requires_approval' in vals and vals['requires_approval']:
            for sale in self:
                if not sale.is_approved:
                    sale._create_approval_activity()
        return res
