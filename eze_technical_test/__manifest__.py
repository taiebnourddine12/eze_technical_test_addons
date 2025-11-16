{
    "name": "Sales Test Module",
    "version": "18.0.0.0.1",
    "description": """
        This module includes all the required developments 
        and solutions for Exercise 1, Exercise 2, and Exercise 3 
        from the Eezee technical test, covering both backend and frontend customizations.
    """,
    "author": "Nourddine Taieb",
    "category": "Sale",
    "license": "Other proprietary",
    "depends": ["sale_management", "point_of_sale", "partner_contact_birthdate"],
    "data": [
        "security/sale_approver_group.xml",
        "security/ir.model.access.csv",
        "views/sale_order_views.xml",
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            'eze_technical_test/static/src/**/*.js',
            'eze_technical_test/static/src/**/*.xml',
        ],
    },
    "application": False,
    "installable": True,
}
