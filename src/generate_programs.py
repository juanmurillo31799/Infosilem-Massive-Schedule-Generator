"""
Programs Generation Script

This script processes student admission records and outputs the `Programs.csv`
needed for the scheduling system, projecting course demands based on language levels,
math placement, and special foundational requirements.
"""

import os
from datetime import datetime
import pandas as pd
import numpy as np

def get_latest_file(directory: str) -> str:
    """Finds the most recently modified file in the directory."""
    files = [f for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f))]
    if not files:
        return None
    latest_file = max(files, key=lambda x: os.path.getmtime(os.path.join(directory, x)))
    return os.path.join(directory, latest_file)

def main():
    # Directories
    path_admissions = "data/dummy_input/Reporte admitidos/"
    path_programs = "data/dummy_input/Programs/"
    
    # Load Main Data
    latest_file_path = get_latest_file(path_admissions)
    if not latest_file_path:
        print("No admissions file found.")
        return
        
    admissions = pd.read_csv(latest_file_path)
    programs_template = pd.read_csv(os.path.join(path_programs, "Programs.csv"))
    
    # Load Reference Data
    # Assuming rangos-ingles contains placement levels mapping
    english_fsm100 = pd.read_excel("data/dummy_input/rangos-ingles.xlsx", sheet_name="CBEN")
    english_pdle = pd.read_excel("data/dummy_input/rangos-ingles.xlsx", sheet_name="PDLE")
    cod_e_ref = pd.read_excel("data/dummy_input/rangos-ingles.xlsx", sheet_name="COD-E")
    
    students_code_e = pd.read_excel("data/dummy_input/Estudiantes-MateriaCodE.xlsx")
    registered_students = pd.read_excel("data/dummy_input/EstudiantesYARegistrados.xlsx", sheet_name="SchedulingSystem")
    
    # Clean Admissions Data
    # Exclude certain activities and campuses to focus on main student body
    admissions = admissions[admissions["ACTIVIDADES"] != "Inspírate Valencia Outgoing"]
    admissions = admissions[admissions["Campus"] != "Sede Galápagos"]
    
    selected_columns = [
        'Banner ID', 'Nombres', 'Apellidos', 'Mail PRINCIPAL', 'Mail USFQ',
        'Tipo Admision', 'Colegio', 'Cód Carrera', 'Carrera', 'Estado Admision',
        'Nota CBEN', 'Nota PDLE', 'Nota D2LMAT', 'Nota CBM', 'Nota 2CBM', 
        'Nota 3CBM', 'Nota CBV', 'Nota 2CBV', 'Nota 3CBV', 'Nota ADOTNT',
        'Fecha 35', 'Retenciones'
    ]
    
    # Filter columns and base rules
    admissions = admissions[selected_columns]
    admissions = admissions[admissions["Estado Admision"] == "Aspirante Aceptado"]
    admissions = admissions[admissions["Colegio"] != "Colegio de Posgrados"]
    admissions = admissions[admissions["Tipo Admision"] == "Primera Admisión"]
    
    # Filter valid programs
    # Only filtering for first semester level ('1')
    active_program_levels = ["1"]
    programs_template = programs_template[programs_template["programLevel"].isin(active_program_levels)]
    
    # Mathematical placement score evaluation
    admissions["PuntajeMAT"] = admissions[["Nota D2LMAT", "Nota CBM", "Nota 2CBM", "Nota 3CBM"]].max(axis=1)
    
    # English placement score evaluation
    admissions["NivelIngles"] = np.nan
    for index, row in admissions.iterrows():
        for j in range(len(english_fsm100)):
            if (row["Nota CBEN"] >= english_fsm100["Min"][j] and row["Nota CBEN"] <= english_fsm100["Max"][j]):
                admissions.at[index, "NivelIngles"] = english_fsm100["Nivel"][j]
                
    admissions["NivelInglesPDLE"] = np.nan
    for index, row in admissions.iterrows():
        for j in range(len(english_pdle)):
            if (row["Nota PDLE"] >= english_pdle["Min"][j] and row["Nota PDLE"] <= english_pdle["Max"][j]):
                admissions.at[index, "NivelInglesPDLE"] = english_pdle["Nivel"][j]
                
    # Final language and mathematics determination
    admissions["NivelIngles"] = np.where(admissions["NivelIngles"].isnull(), admissions["NivelInglesPDLE"], admissions["NivelIngles"])
    admissions["NivelMAT"] = np.where(admissions["PuntajeMAT"] >= 900, "MAT", "PRECALCULO")
    admissions["NivelMAT"] = np.where(admissions["PuntajeMAT"].isnull(), np.nan, admissions["NivelMAT"])
    
    # Special Program Rules (Generic fallback for example program codes)
    admissions["NivelMAT"] = np.where(admissions["Cód Carrera"] == "1AGE", "MAT", admissions["NivelMAT"])
    
    # Foundation Writing Placement
    admissions["PuntajeCBV"] = admissions[["Nota CBV", "Nota 2CBV", "Nota 3CBV"]].max(axis=1)
    admissions["NivelEscritura"] = np.where(admissions["PuntajeCBV"] <= 780, "Fundamentos", "Escritura")
    
    # Merge Code E Data
    admissions = admissions.merge(cod_e_ref, how="left", on="Cód Carrera")
    
    # Impute missing values with defaults
    admissions["NivelMAT"] = np.where(admissions["NivelMAT"].isnull(), "MAT", admissions["NivelMAT"])
    admissions["NivelIngles"] = np.where(admissions["NivelIngles"].isnull(), 5, admissions["NivelIngles"])
    admissions['NivelIngles'] = admissions['NivelIngles'].astype(int)
    admissions["NivelEscritura"] = np.where(admissions["NivelEscritura"].isnull(), "ESP", admissions["NivelEscritura"])
    
    # Separation by Academic Groups
    engineering_group = ["Ciencias e Ingenierías", "Ciencias Biológicas y Ambienta"]
    engineering = admissions[admissions["Colegio"].isin(engineering_group)].copy()
    engineering = engineering[engineering["Cód Carrera"] != "1BIO"]
    
    engineering["CodMat"] = np.where(engineering["NivelMAT"] == "PRECALCULO", "C", "")
    
    def apply_logic_engineering(row):
        if isinstance(row['NivelIngles'], int) and row['NivelIngles'] <= 3:
            return f"{row['Cód Carrera']}.{row['NivelIngles']}{row['CodMat']}"
        elif row['NivelIngles'] == 'E':
            return f"{row['Cód Carrera']}.E{row['CodMat']}"
        return f"{row['Cód Carrera']}.{row['CodMat']}"
        
    engineering['PreResult'] = engineering.apply(apply_logic_engineering, axis=1)
    engineering['Result'] = engineering.apply(lambda row: row['Cód Carrera'] if row['PreResult'].endswith('.') else row['PreResult'], axis=1)
    
    undergrad = admissions[~admissions["Colegio"].isin(engineering_group)].copy()
    undergrad = undergrad[undergrad["Cód Carrera"] != "1BTC"]
    
    def apply_logic_undergrad(row):
        if isinstance(row['NivelIngles'], int) and row['NivelIngles'] <= 3:
            return f"{row['Cód Carrera']}.{row['NivelIngles']}"
        elif row['NivelIngles'] == 'E':
            return f"{row['Cód Carrera']}.E"
        return row['Cód Carrera']
        
    undergrad['Result'] = undergrad.apply(apply_logic_undergrad, axis=1)
    
    # Foundation Writing Special Rule Check
    writing_programs = ['1ADM', '1ANT', '1ECO', '1FIS'] # Example anonymized list
    writing = admissions[admissions["Cód Carrera"].isin(writing_programs)].copy()
    writing["Result"] = np.where(writing["NivelEscritura"] == "Fundamentos", "X", "")
    
    # Output Cleaning & Consolidation
    cols = ["Banner ID", "Nombres", "Apellidos", "Result"]
    engineering = engineering[cols]
    undergrad = undergrad[cols]
    
    complete = pd.concat([engineering, undergrad])
    complete = complete.merge(writing[["Banner ID", "Result"]], on="Banner ID", how="left")
    
    def apply_logic_writing(row):
        if pd.notna(row["Result_y"]) and str(row["Result_y"]) != '':
            res_x_str = str(row['Result_x'])
            res_y_str = str(row['Result_y'])
            if '.' in res_x_str:
                return res_x_str + res_y_str
            return res_x_str + "." + res_y_str
        return row['Result_x']
        
    complete['Result'] = complete.apply(apply_logic_writing, axis=1)
    complete = complete[["Banner ID", "Nombres", "Apellidos", "Result"]]
    
    # Resolve against special student lists
    final = pd.merge(complete, students_code_e[['Banner ID', 'Result']], on='Banner ID', how='left', suffixes=('', '_new'))
    final['Result'] = final['Result_new'].combine_first(final['Result'])
    final.drop(columns='Result_new', inplace=True)
    
    # Filter already registered
    final = final[~final["Banner ID"].isin(registered_students["Banner ID"])]
    
    # Group and prepare Programs file
    grouped_final = final.groupby('Result').size().reset_index(name='currentProjectedEnrollment')
    grouped_final.rename(columns={'Result': 'identifier'}, inplace=True)
    
    programs_new = pd.merge(programs_template, grouped_final[['identifier', 'currentProjectedEnrollment']], on='identifier', how='left', suffixes=('', '_new'))
    programs_new['currentProjectedEnrollment'] = programs_new['currentProjectedEnrollment_new'].fillna(0).astype(int)
    programs_new.drop(columns='currentProjectedEnrollment_new', inplace=True)
    
    # Export Outputs
    programs_new.set_index("faculty.identifier", inplace=True)
    programs_new.to_csv("data/output/Programs.csv")
    
    final['Enumeration'] = final.groupby('Result').cumcount() + 1
    final["KEY"] = final["Result"] + "." + final["Enumeration"].astype(str)
    
    os.makedirs("data/output/Pre archivo banner/", exist_ok=True)
    current_datetime = datetime.now().strftime("%Y%m%d_%H%M")
    final.to_csv(f"data/output/Pre archivo banner/Pre_banner_{current_datetime}.csv", index=False)
    print("Programs generation successfully completed.")

if __name__ == "__main__":
    main()
