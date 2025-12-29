import os
from datetime import datetime
import math

script_dir = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(script_dir, 'file.txt')

def get_quarterly_age(dob):
    """
    Calculate the quarterly age based on the date of birth.
    """
    birth_date = datetime.strptime(dob, '%Y-%m-%d')
    today = datetime.now()

    total_days = (today - birth_date).days
    age = total_days / 365.25

    quarterly_age = round(age * 4) / 4
    return float(quarterly_age)

def get_gli_scores(dob, gender, height):
    """
    Calculate GLI scores based on date of birth, gender, and height using lookup tables.
    """
    for path in ["FEV1.csv", "FVC.csv", "IC.csv", "FRC.csv", "VC.csv"]:
        lookup_dir = os.path.abspath(os.path.join(script_dir, '..', 'data', 'lookup_tables', gender.lower(), path))
        # print(lookup_dir)
        M = None
        age = get_quarterly_age(dob)
        # print(age)
        # no use of numpy due to precision issues
        with open(lookup_dir, 'r') as file:
            rows = file.readlines()
            for row in rows:
                if float(row.split(',')[0].strip()) == age:
                    M = float(row.split(",")[1])
                    break

        if M is None:
            raise ValueError(f"No data found for age {age} in {path}")

        if gender.lower() == 'male':
            if  path == 'FEV1.csv':
                FEV1 = math.exp(-11.399108 + (2.462664 * math.log(height)) - (0.011394 * math.log(age)) + M)

            if path == 'FVC.csv':
                FVC  = math.exp(-12.629131 + (2.727421 * math.log(height)) + (0.009174 * math.log(age)) + M)

            if path == 'IC.csv':
                IC = math.exp(-10.121688 + 0.001265 * age + 2.188801 * math.log(height) + M)	

            if path == 'VC.csv':
                VC = math.exp(-10.134371 - 0.003532 * age + 2.307980 * math.log(height) + M)

            if path == 'FRC.csv':
                FRC = math.exp(-13.4898 + 0.1111 * math.log(age) + 2.7634 * math.log(height) + M)		

        else:
            if  path == 'FEV1.csv':
                FEV1 = math.exp(-10.901689 + (2.385928 * math.log(height)) - (0.076386 * math.log(age)) + M)

            if path == 'FVC.csv':
                FVC = math.exp(-12.055901 + 2.621579*math.log(height) - 0.035975*math.log(age) + M)

            if path == 'IC.csv':
                IC = math.exp(-9.4438787 - 0.0002484 * age + 2.0312769 * math.log(height) + M)	

            if path == 'VC.csv':
                VC = math.exp(-9.230600 - 0.005517 * age + 2.116822 * math.log(height) + M)	

            if path == 'FRC.csv':
                FRC = math.exp(-12.7674 + 0.1251 * math.log(age) + 2.6049 * math.log(height) + M)	

    # print(FEV1, FVC, IC, FRC, VC)
    return {"fev1": FEV1, "fvc": FVC, "ic": IC, "frc": FRC, "vc": VC, "tv": VC*0.1}

print(get_gli_scores('2003-07-03', 'male', 190))