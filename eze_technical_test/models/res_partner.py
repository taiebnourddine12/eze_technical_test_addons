from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError

from odoo import models, fields, api, _


class ResPartner(models.Model):
    _inherit = "res.partner"

    @api.model
    def _load_pos_data_fields(self, config_id):
        fields = super()._load_pos_data_fields(config_id)
        fields += ["birthdate_date", "age"]
        return fields