
# STEP 1: Import Libraries

from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Float,
    ForeignKey
)

from sqlalchemy.orm import (
    declarative_base,
    sessionmaker,
    relationship
)

from sqlalchemy.engine import URL

import pandas as pd
import joblib


# STEP 2: Application Setup

app = FastAPI()

templates = Jinja2Templates(directory="templates")


# STEP 3: MySQL Connection

connection_url = URL.create(

    drivername="mysql+pymysql",

    username="root",

    password="YOUR_MYSQL_PASSWORD",

    host="127.0.0.1",

    port=3306,

    database="ml_test"

)

engine = create_engine(connection_url)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


# STEP 4: Existing InsuranceInput Table

class InsuranceInput(Base):

    __tablename__ = "insurance_input"

    id = Column(Integer, primary_key=True, index=True)

    age = Column(Integer)

    sex = Column(String(20))

    bmi = Column(Float)

    children = Column(Integer)

    smoker = Column(String(10))

    region = Column(String(30))

    prediction = relationship(

        "InsurancePredictOutput",

        back_populates="insurance_input",

        uselist=False

    )


# STEP 5: New InsurancePredictOutput Table

class InsurancePredictOutput(Base):

    __tablename__ = "insurance_predict_output"

    id = Column(Integer, primary_key=True, index=True)

    insurance_input_id = Column(

        Integer,

        ForeignKey("insurance_input.id"),

        unique=True,

        nullable=False

    )

    predicted_charges = Column(Float)

    insurance_input = relationship(

        "InsuranceInput",

        back_populates="prediction"

    )


# STEP 6: Create Tables in MySQL

Base.metadata.create_all(bind=engine)


# STEP 7: Load ML Model

model = joblib.load("lr_model.pkl")

print("ML Model Loaded Successfully!")


# STEP 8: Home Page

@app.get("/")
def home(request: Request):

    return templates.TemplateResponse(

        request=request,

        name="index.html",

        context={"message": ""}

    )


# STEP 9: Form Submission + ML Prediction

@app.post("/submit")
def submit_form(

    request: Request,

    age: int = Form(...),

    sex: str = Form(...),

    bmi: float = Form(...),

    children: int = Form(...),

    smoker: str = Form(...),

    region: str = Form(...)

):

    db = SessionLocal()

    try:

        # STEP 9.1: Save User Input

        new_record = InsuranceInput(

            age=age,

            sex=sex,

            bmi=bmi,

            children=children,

            smoker=smoker,

            region=region

        )

        db.add(new_record)


        # STEP 9.2: Generate Input ID

        db.flush()


        # STEP 9.3: Convert Input into DataFrame

        input_df = pd.DataFrame([{

            "age": age,

            "sex": sex,

            "bmi": bmi,

            "children": children,

            "smoker": smoker,

            "region": region

        }])


        # STEP 9.4: Send Input to ML Model

        prediction = model.predict(input_df)

        predicted_charges = float(prediction[0])


        # STEP 9.5: Save Prediction in Second Table

        new_prediction = InsurancePredictOutput(

            insurance_input_id=new_record.id,

            predicted_charges=predicted_charges

        )

        db.add(new_prediction)


        # STEP 9.6: Commit Both Records

        db.commit()

        message = "Data and Prediction Saved Successfully!"


    except Exception as e:

        db.rollback()

        message = f"Error: {e}"


    finally:

        db.close()


    # STEP 9.7: Return Existing HTML Page

    return templates.TemplateResponse(

        request=request,

        name="index.html",

        context={"message": message}

    )









