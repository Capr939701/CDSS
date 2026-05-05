def validate_prediction_input(data):
    """
    Robust validation for clinical symptom inputs.
    Ensures all required fields are present and contain valid binary/boolean values.
    """
    if not data or not isinstance(data, dict):
        return False, "Invalid request format. Expected JSON object."

    required_fields = [
        "fever", "cough", "fatigue", "headache", "nausea",
        "chills", "sore_throat", "chest_pain", "vomiting", "body_ache", 
        "shortness_of_breath", "loss_of_appetite", "stomach_pain", "skin_rash", "joint_pain"
    ]
    
    # 1. Check for missing fields
    missing = [field for field in required_fields if field not in data]
    if missing:
        return False, f"Missing required symptom fields: {', '.join(missing)}"
    
    # 2. Validate data types and values
    valid_values = [0, 1, True, False, "0", "1"]
    for field in required_fields:
        value = data[field]
        if value not in valid_values:
            return False, f"Invalid input for '{field}': {value}. Expected 0, 1, or boolean."

    return True, None

def normalize_symptoms(data):
    """Converts various binary formats (true/false, '0'/'1') into pure integers 0 or 1."""
    required_fields = [
        "fever", "cough", "fatigue", "headache", "nausea",
        "chills", "sore_throat", "chest_pain", "vomiting", "body_ache", 
        "shortness_of_breath", "loss_of_appetite", "stomach_pain", "skin_rash", "joint_pain"
    ]
    normalized = {}
    for field in required_fields:
        val = data.get(field)
        if val in [True, 1, "1"]:
            normalized[field] = 1
        else:
            normalized[field] = 0
    return normalized
