from flask import Flask, render_template, request, jsonify, session
import joblib
import pandas as pd
import os
from pathlib import Path

from database import init_db, get_db
from auth import auth_bp, login_required

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent

app.config["SECRET_KEY"] = os.environ.get(
    "FLASK_SECRET_KEY",
    "local-dev-secret-change-before-deployment"
)

app.config["DATABASE"] = str(
    BASE_DIR / "data" / "homeprice.db"
)

init_db(app)
app.register_blueprint(auth_bp)
# ---------------------------------------------------------
# Load trained model
# ---------------------------------------------------------

MODEL_PATH = "model/house_price_model.pkl"

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(
        "Model not found. Please run train_model.py first."
    )

model = joblib.load(MODEL_PATH)


# ---------------------------------------------------------
# Home page
# ---------------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------------------------------------------------------
# Prediction API
# ---------------------------------------------------------

@app.route("/predict", methods=["POST"])
def predict():

    try:

        data = request.get_json()

        # ---------------------------------------------
        # Validate input
        # ---------------------------------------------

        required_fields = [
            "location",
            "area_sqft",
            "bedrooms",
            "bathrooms",
            "property_age",
            "floor",
            "total_floors",
            "parking",
            "furnishing"
        ]

        for field in required_fields:

            if field not in data:
                return jsonify({
                    "success": False,
                    "error": f"Missing field: {field}"
                }), 400


        # ---------------------------------------------
        # Convert numeric values
        # ---------------------------------------------

        area_sqft = float(data["area_sqft"])
        bedrooms = int(data["bedrooms"])
        bathrooms = int(data["bathrooms"])
        property_age = int(data["property_age"])
        floor = int(data["floor"])
        total_floors = int(data["total_floors"])
        parking = int(data["parking"])


        # ---------------------------------------------
        # Basic validation
        # ---------------------------------------------

        if area_sqft <= 0:
            return jsonify({
                "success": False,
                "error": "Area must be greater than 0."
            }), 400

        if bedrooms < 1:
            return jsonify({
                "success": False,
                "error": "Bedrooms must be at least 1."
            }), 400

        if bathrooms < 1:
            return jsonify({
                "success": False,
                "error": "Bathrooms must be at least 1."
            }), 400

        if property_age < 0:
            return jsonify({
                "success": False,
                "error": "Property age cannot be negative."
            }), 400

        if floor < 0:
            return jsonify({
                "success": False,
                "error": "Floor cannot be negative."
            }), 400

        if total_floors < 1:
            return jsonify({
                "success": False,
                "error": "Total floors must be at least 1."
            }), 400

        if floor >= total_floors:
            return jsonify({
                "success": False,
                "error": "Floor must be lower than total floors."
            }), 400


        # ---------------------------------------------
        # Create input DataFrame
        # ---------------------------------------------

        input_data = pd.DataFrame([{

            "location": data["location"],

            "area_sqft": area_sqft,

            "bedrooms": bedrooms,

            "bathrooms": bathrooms,

            "property_age": property_age,

            "floor": floor,

            "total_floors": total_floors,

            "parking": parking,

            "furnishing": data["furnishing"]

        }])


        # ---------------------------------------------
        # Make prediction
        # ---------------------------------------------

        prediction = model.predict(
            input_data
        )[0]

        prediction = max(
            0,
            float(prediction)
        )


        # ---------------------------------------------
        # Return response
        # ---------------------------------------------

        return jsonify({

            "success": True,

            "prediction": round(
                prediction,
                2
            )

        })


    except ValueError:

        return jsonify({

            "success": False,

            "error": "Please enter valid numeric values."

        }), 400


    except Exception as error:

        print(
            f"Prediction error: {error}"
        )

        return jsonify({

            "success": False,

            "error": "Something went wrong while predicting the price."

        }), 500


# ---------------------------------------------------------
# Run application
# ---------------------------------------------------------

if __name__ == "__main__":

    app.run(
        debug=True
    )