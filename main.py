from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Annotated,Optional
import json

app = FastAPI()

class patient(BaseModel):
    id:Annotated[int,Field(...,description="id of the patient")]
    name:Annotated[str,Field(...,description="name of the patient")]
    age:Annotated[int,Field(...,description="age of the patient")]
    gender:Annotated[str,Field(...,description="gender of the patient")]

class patientupdate(BaseModel):
    name:Annotated[Optional[str],Field(default=None)]
    age:Annotated[Optional[int],Field(default=None)]
    gender:Annotated[Optional[str],Field(default=None)]

def load_data():
    with open("patients.json", "r") as f:
        data = json.load(f)
        return data


def save_data(data):
    with open("patients.json", "w") as f:
        json.dump(data, f, indent=4)

@app.get("/view")
def view():
    data =load_data()
    return data

@app.get("/patients/{patient_id}")
def get_patient(patient_id: int):
    data = load_data()

    for patient in data:
        if patient["id"] == patient_id:
            return patient

    return {"error": "patient not found"}

@app.get("/")
def home():
    return {"message": "FastAPI working"}

@app.get("/about")
def about():
    return {"message":"campus is an education platform where you can learn ai"}

@app.post("/create")
def create_patient(patient: patient):

    # existing data load
    data = load_data()

    # check if patient already exists
    if str(patient.id) in data:
        raise HTTPException(
            status_code=400,
            detail="Patient already exists")

    # add new patient
    data[str(patient.id)] = patient.model_dump(exclude={"id"})

    # save data
    save_data(data)

    return JSONResponse(status_code=201,
        content={"message": "Patient created successfully"})


@app.put("/edit{patient_id}")
def update_patient(patient_id:str,patient_update:patientupdate):
    data=load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404,detail="patient not found")
    existing_patient_info=data[patient_id]

    updates_patient_info=patient_update.model_dump(exclude_unset=True)

    for key, value in updates_patient_info.items():
        existing_patient_info[key]=value

    existing_patient_info["id"]=patient_id
    patient_pydantic_obj=patient(**existing_patient_info)
    existing_patient_info=patient_pydantic_obj.model_dump(exclude="id")

#add to dictionary
    data[patient_id]=existing_patient_info

    save_data(data)

    return JSONResponse(status_code=204,content={"message":"patient updated"})

@app.delete("/delete/{patient_id}")
def patient_delete(patient_id:str):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404,content="patient patient not found")
    del data[patient_id]
    save_data(data)

    return JSONResponse(status_code=204,content={"message":"patient is deleted"})
