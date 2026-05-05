import pickle
import numpy as np
import pandas as pd
import os
from utils.logger import logger
from utils.helpers import time_function

class ModelService:
    def __init__(self, model_path="model.pkl"):
        self.model_path = model_path
        self.model = self._load_model()
        
        # Medicine mapping based on dataset diseases
        self.disease_info = {
            "Viral Fever": {
                "medicine": "Paracetamol",
                "dosage": "500mg as needed",
                "prescription": "Rest, stay hydrated, monitor temperature.",
                "general_instructions": "Avoid oily food, take warm fluids, rest for at least 3 days."
            },
            "Dengue": {
                "medicine": "Supportive Care",
                "dosage": "As directed by physician",
                "prescription": "Immediate consultation required. Stay hydrated, rest.",
                "general_instructions": "Monitor platelet count, use mosquito nets, avoid aspirin."
            },
            "Common Cold": {
                "medicine": "Antihistamines",
                "dosage": "Once daily",
                "prescription": "Warm fluids, rest, avoid cold triggers.",
                "general_instructions": "Gargle with warm salt water, use a humidifier, keep warm."
            },
            "Flu": {
                "medicine": "Oseltamivir",
                "dosage": "75mg twice daily",
                "prescription": "Antiviral treatment, rest, hydration.",
                "general_instructions": "Isolate from others, cover mouth while coughing, finish medication course."
            },
            "Food Poisoning": {
                "medicine": "ORS / Probiotics",
                "dosage": "Frequent small sips",
                "prescription": "Rehydration is key. Avoid solid foods initially.",
                "general_instructions": "Eat light foods like bananas/rice once stable, avoid dairy for 24h."
            },
            "Malaria": {
                "medicine": "Antimalarials",
                "dosage": "As per doctor's advice",
                "prescription": "Urgent medical attention needed. Complete the course.",
                "general_instructions": "Control fever with sponging, watch for signs of jaundice, rest."
            },
            "Bronchitis": {
                "medicine": "Cough Suppressants",
                "dosage": "10ml thrice daily",
                "prescription": "Steam inhalation, avoid smoke, rest.",
                "general_instructions": "Drink plenty of water, avoid allergens, use chest rubs if needed."
            },
            "Typhoid": {
                "medicine": "Antibiotics (Ciprofloxacin)",
                "dosage": "500mg twice daily for 7 days",
                "prescription": "Blood test required. Complete antibiotic course. High fluid intake.",
                "general_instructions": "Eat well-cooked food, drink boiled water, rest extensively."
            },
            "Pneumonia": {
                "medicine": "Antibiotics / Antivirals",
                "dosage": "As per severity",
                "prescription": "Chest X-ray may be needed. Monitor oxygen levels. Rest.",
                "general_instructions": "Deep breathing exercises, stay warm, avoid cold drinks."
            },
            "Migraine": {
                "medicine": "Sumatriptan / NSAIDs",
                "dosage": "At onset of headache",
                "prescription": "Identify and avoid triggers. Rest in a dark, quiet room.",
                "general_instructions": "Maintain regular sleep patterns, stay hydrated, manage stress."
            },
            "Anemia": {
                "medicine": "Iron Supplements",
                "dosage": "Once daily after meals",
                "prescription": "Include iron-rich food in diet. Check hemoglobin levels.",
                "general_instructions": "Eat leafy greens, meat, and citrus fruits (Vit C helps absorption)."
            },
            "Gastritis": {
                "medicine": "Antacids (Omeprazole)",
                "dosage": "20mg before breakfast",
                "prescription": "Avoid spicy and acidic foods. Eat smaller, frequent meals.",
                "general_instructions": "Limit caffeine and alcohol, avoid lying down immediately after eating."
            },
            "Sinusitis": {
                "medicine": "Decongestants / Saline Spray",
                "dosage": "Twice daily",
                "prescription": "Steam inhalation. Stay hydrated. Avoid allergens.",
                "general_instructions": "Apply warm compress to face, avoid sudden temperature changes."
            },
            "Tuberculosis": {
                "medicine": "Rifampicin / Isoniazid (DOTS)",
                "dosage": "Long-term course",
                "prescription": "Strict adherence to DOTS therapy. Regular checkups required.",
                "general_instructions": "High protein diet, ensure ventilation, cover mouth with mask."
            },
            "Heat Stroke": {
                "medicine": "Electrolytes / Cool Fluids",
                "dosage": "Immediate oral rehydration",
                "prescription": "Cool down body immediately. Move to shade. Medical emergency.",
                "general_instructions": "Use wet cloths to cool skin, avoid direct sun, drink plenty of water."
            }
        }

    def _load_model(self):
        try:
            if os.path.exists(self.model_path):
                model = pickle.load(open(self.model_path, "rb"))
                logger.info(f"Model loaded successfully from {self.model_path}")
                return model
            logger.error(f"Model file not found at {self.model_path}")
            return None
        except Exception as e:
            logger.exception(f"Model Load Error: {e}")
            return None

    @time_function
    def predict(self, data):
        if not self.model:
            logger.error("Prediction attempted but model is not loaded.")
            return None, "Model not loaded"

        try:
            # Only use features the model was trained on
            if hasattr(self.model, "feature_names_in_"):
                model_features = list(self.model.feature_names_in_)
                filtered_data = {k: data[k] for k in model_features if k in data}
            else:
                filtered_data = data

            features = pd.DataFrame([filtered_data])
            prediction = self.model.predict(features)[0]

            if hasattr(self.model, "predict_proba"):
                confidence = float(np.max(self.model.predict_proba(features)) * 100)
            else:
                confidence = 75.0

            info = self.disease_info.get(prediction, {
                "medicine": "Consult doctor",
                "dosage": "-",
                "prescription": "Further diagnosis required."
            })

            result = {
                "predicted_disease": prediction,
                "confidence": round(confidence, 2),
                **info
            }
            logger.info(f"Prediction successful: {prediction} ({confidence:.2f}%)")
            return result, None
        except Exception as e:
            logger.exception(f"Prediction logic error: {e}")
            return None, str(e)

# Global instance for easy access
model_service = ModelService()
