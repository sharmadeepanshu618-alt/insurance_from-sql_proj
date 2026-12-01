
from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates

from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.engine import URL

#Application setup
app = FastAPI()

templates = Jinja2Templates(directory="templates")

connection_url = URL.create(
    drivername="mysql+pymysql",
    username="root",
    password="Deepanshu@2802",
    host="127.0.0.1",
    port=3306,
    database="ml_test"
)

engine = create_engine(connection_url)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

class InsuranceInput(Base):

    __tablename__ = "insurance_input"

    id = Column(Integer, primary_key=True, index=True)
    age = Column(Integer)
    sex = Column(String(20))
    bmi = Column(Float)
    children = Column(Integer)
    smoker = Column(String(10))
    region = Column(String(30))
    


Base.metadata.create_all(bind=engine)

@app.get("/")
def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"message": ""}
    )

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
        new_record = InsuranceInput(
            age=age,
            sex=sex,
            bmi=bmi,
            children=children,
            smoker=smoker,
            region=region
            
        )

        db.add(new_record)
        db.commit()

        message = "Data Saved Successfully!"

    except Exception as e:
        db.rollback()
        message = f"Error: {e}"

    finally:
        db.close()

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"message": message}
    )







