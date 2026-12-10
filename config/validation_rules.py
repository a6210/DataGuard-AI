VALIDATION_RULES = {
    "customer_id": {
        "nullable": False,
        "unique": True,
        "type": "integer"
    },

    "name": {
        "nullable": False,
        "type": "string"
    },

    "age": {
        "nullable": True,
        "type": "numeric",
        "min": 0,
        "max": 120
    },

    "state": {
        "nullable": False,
        "type": "string",
        "allowed_values": [
            "Florida",
            "Texas",
            "California"
        ]
    },

    "email": {
        "nullable": False,
        "type": "string",
        "pattern": r"^[\w\.-]+@[\w\.-]+\.\w+$"
    },

    "signup_date": {
        "nullable": False,
        "type": "date"
    }
}