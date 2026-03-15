import pandas as pd
import numpy as np

# 1. Reporte admitidos
admissions_cols = [
    'Banner ID', 'Nombres', 'Apellidos', 'Mail PRINCIPAL', 'Mail USFQ',
    'Tipo Admision', 'Colegio', 'Cód Carrera', 'Carrera', 'Estado Admision',
    'Nota CBEN', 'Nota PDLE', 'Nota D2LMAT', 'Nota CBM', 'Nota 2CBM',
    'Nota 3CBM', 'Nota CBV', 'Nota 2CBV', 'Nota 3CBV', 'Nota ADOTNT',
    'Fecha 35', 'Retenciones', 'ACTIVIDADES', 'Campus'
]

admissions_data = [
    ['D0001001', 'John', 'Doe', 'jdoe@personal.com', 'jdoe@uni.edu', 'Primera Admisión', 'Ciencias e Ingenierías', 'CS101', 'Computer Science', 'Aspirante Aceptado', 85, np.nan, 950, np.nan, np.nan, np.nan, np.nan, np.nan, np.nan, np.nan, '2025-01-01', 'None', 'None', 'Main'],
    ['D0001002', 'Jane', 'Smith', 'jsmith@personal.com', 'jsmith@uni.edu', 'Primera Admisión', 'Business', 'BA101', 'Business Admin', 'Aspirante Aceptado', 70, np.nan, 800, np.nan, np.nan, np.nan, np.nan, np.nan, np.nan, np.nan, '2025-01-01', 'None', 'None', 'Main'],
    ['D0001003', 'Alice', 'Johnson', 'ajohnson@personal.com', 'ajohnson@uni.edu', 'Primera Admisión', 'Arts', 'AR101', 'Fine Arts', 'Aspirante Aceptado', 95, np.nan, 700, np.nan, np.nan, np.nan, np.nan, np.nan, np.nan, np.nan, '2025-01-01', 'None', 'None', 'Main'],
]
df_admissions = pd.DataFrame(admissions_data, columns=admissions_cols)
df_admissions.to_csv('data/dummy_input/Reporte admitidos/Aspirantes Pregrado (NEW).csv', index=False)

# 2. Programs
programs_cols = [
    'faculty.identifier', 'department.identifier', 'identifier', 'description', 
    'marker', 'note', 'programLevel', 'detail', 'finalize', 'inactive', 
    'initialProjectedEnrollment', 'initialProjectedEnrollmentLabel', 
    'currentProjectedEnrollment', 'sysGenCrsCmbCreationEnabled', 
    'sysGenCrsCmbRetain', 'courseCombinationType.identifier'
]
programs_data = [
    ['ENG', 'CS', 'CS-PGM-01', 'CS First Year', 'M1', '', 'UG', '', False, False, 100, '', 100, True, True, 'Standard'],
    ['BUS', 'BA', 'BA-PGM-01', 'BA First Year', 'M1', '', 'UG', '', False, False, 150, '', 150, True, True, 'Standard'],
]
df_programs = pd.DataFrame(programs_data, columns=programs_cols)
df_programs.to_csv('data/dummy_input/Programs/Programs.csv', index=False)

# 3. Demand allocations
da_cols = ['program.identifier', 'identifier', 'demand']
da_data = [
    ['CS-PGM-01', 'DA_01', 3],
    ['BA-PGM-01', 'DA_02', 2],
]
df_da = pd.DataFrame(da_data, columns=da_cols)
df_da.to_csv('data/dummy_input/Demand_allocations/Demand allocations.csv', index=False)

da_comp_cols = ['program.identifier', 'program.programLevel', 'allocationDemand.identifier', 'course.identifier', 'component.identifier']
da_comp_data = [
    ['CS-PGM-01', 1, 'DA_01', 'CS101', 'LEC'],
    ['CS-PGM-01', 1, 'DA_01', 'MATH101', 'LEC'],
    ['BA-PGM-01', 1, 'DA_02', 'BA101', 'LEC'],
]
df_da_comp = pd.DataFrame(da_comp_data, columns=da_comp_cols)
df_da_comp.to_csv('data/dummy_input/Demand_allocations/Demand allocations - Demand allocation components.csv', index=False)

# 4. rangos-ingles.xlsx
with pd.ExcelWriter('data/dummy_input/rangos-ingles.xlsx') as writer:
    pd.DataFrame({'Min': [0, 80, 90], 'Max': [79, 89, 100], 'Nivel': [1, 2, 3]}).to_excel(writer, sheet_name='CBEN', index=False)
    pd.DataFrame({'Min': [0, 50, 75], 'Max': [49, 74, 100], 'Nivel': [1, 2, 3]}).to_excel(writer, sheet_name='PDLE', index=False)
    pd.DataFrame({'Cód Carrera': ['CS101', 'BA101'], 'Result': ['Pass', 'Pass']}).to_excel(writer, sheet_name='COD-E', index=False)

# 5. Other required files
df_students = pd.DataFrame({'Banner ID': ['D0001003'], 'Result': ['Pass']})
df_students.to_excel('data/dummy_input/Estudiantes-MateriaCodE.xlsx', index=False)

with pd.ExcelWriter('data/dummy_input/EstudiantesYARegistrados.xlsx') as writer:
    df_students.to_excel(writer, sheet_name='SchedulingSystem', index=False)

print("Dummy data successfully generated.")
