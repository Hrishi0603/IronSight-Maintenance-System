import os
import django
import sys
import re
from datetime import datetime

# This is the crucial part to set up the Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'inventory_management.settings')
django.setup()

# Now you can import your models
from inventory.models import Equipment, MaintenanceRecord
from django.contrib.auth.models import User

# --- ALL HISTORICAL DATA ---

EQUIPMENT_DATA = [
    {"tag_no": "K1G1M1", "name": "MVR-1", "location": "GROUND FLOOR VACUUM PUMP ROOM"},
    {"tag_no": "K2G1M1", "name": "MVR-2", "location": "GROUND FLOOR VACUUM PUMP ROOM"},
]

MAINTENANCE_DATA = [
    # --- MVR-1 Data ---
    {'date': '4/25/2014', 'tag_no': 'K1G1M1', 'problem': 'LUBRICATION TO BE DONE', 'action': "MVR-1 OIL REPLACED,MOTOR FAN CLEANED & IT'S OIL SUMP AND BEARING HOUSING CLEANING DONE.CHECKED LUBRICATION NOZZLE AND FLOW SETTING DONE."},
    {'date': '7/10/2014', 'tag_no': 'K1G1M1', 'problem': 'INSPECTION OF COUPLING BUSH', 'action': 'COUPLING BUSH REPLACED.'},
    {'date': '27/05/2016', 'tag_no': 'K1G1M1', 'problem': 'ABNORMAL NOISE OBSERVED IN BEARING HOUSING.', 'action': 'WE HAVE PLANNED HOWDEN ENGINEER VISIT AT SITE TO REPLACE BEARING HOUSING OF MVR -2 AFTER COMPLETION OF MVR-2 WORK DURING HEALTH CHECK UP OF MVR-1 ,ABNORMAL NOISE OBSERVED IN MVR-1 BEARING HOUSING . SO DECIDED TO OVERHAUL THIS HOUSING ALSO.WE HAD REPLACED BOTH SIDE BEARINGS,O-RING SET IN FAULTY BEARING HOUSING .REPLACED CARBON RING SET.DURING FITTING OF SHAFT SLEEVE ,IT WAS CRACKED SO FITTED MVR-2 USED SHAFT SLEEVE.REPLACED BOTH SIDE BEARINGS OF MOTOR,OIL REPLACED,BEATHER FILTER REPLACED,COUPLING BUSH PART REPLACED.ALIGNMENT DONE AND TAKEN TRAIL.WORKING OK.'},
    {'date': '27/05/2016', 'tag_no': 'K1G1M1', 'problem': 'OVERHAULING OF MOTOR', 'action': 'MOTOR OVERHAULING DONE'},
    {'date': '3/6/2018', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': "MVR-1 OIL REPLACED,MOTOR FAN CLEANED & IT'S OIL SUMP AND BEARING HOUSING CLEANING DONE.CHECKED LUBRICATION NOZZLE AND FLOW SETTING DONE."},
    {'date': '3/15/2018', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'REPLACED VIBRATION PAD.'},
    {'date': '17/07/2018', 'tag_no': 'K1G1M1', 'problem': 'ABNORMAL NOISE WAS OBSERVED IN BEARING HOUSING', 'action': 'PLANNED HOWDEN ENGINEER VISIT AT SITE.WE HAD REPLACED BOTH SIDE BEARINGS,LABBY RING SEAL,O-RING SET IN OLD BEARING HOUSING WHICH WE HAVE AS A SPARE. REMOVED FAULTY BEARING HOUSING AND INSTALLED THIS SPARE IN REPAIRED BEARING HOUSING.REPLACED CARBON RING SET AND NEW SHAFT SLEEVE,REPLACED BOTH SIDE BEARINGS OF MOTOR,OIL REPLACED,BEATHER FILTER AND FILLING FILTER REPLACED,COUPLING BUSH PART REPLACED,DONE ALIGNMENT AND TAKEN TRAIL.MVR WORKING OK.REMOVED SHAFT SLEEVE(MVR-2 USED SHAFT SLEEVE WHICH WAS FITTED IN LAST OVERHAULING) FROM FAULTY BEARING HOUSING,FAULTY BEARING HOUSING REPAIRING PENDING.'},
    {'date': '9/16/2018', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': "MVR-1 OIL REPLACED,MOTOR FAN CLEANED & IT'S OIL SUMP AND BEARING HOUSING CLEANING DONE.CHECKED LUBRICATION NOZZLE AND FLOW SETTING DONE."},
    {'date': '10/23/2018', 'tag_no': 'K1G1M1', 'problem': 'OIL FILTER CHOCKED', 'action': 'OIL FILTER REPLACED WITH NEW ONE'},
    {'date': '2/21/2019', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': "MVR-1 OIL REPLACED,MOTOR FAN CLEANED & IT'S OIL SUMP AND BEARING HOUSING CLEANING DONE.CHECKED LUBRICATION NOZZLE AND FLOW SETTING DONE."},
    {'date': '07/08/2019', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'MVR COUPLING BUSHING CHECKED FOUND OK.MVR CIP NOZZLE CLEANED AND ALL GASKET REPLACED.MVR IMPELLER CHECKED FOUND OK.ALL SUPPORT CLAMPS CHECKED AND TIGHTENED OIL COOLER CHECKED AND CLEANED. THERMOSTATE COUPLE REPLACED WITH NEW ONE.ALL FOUNDATION BOLTS TIGHTENED. MOTOR AND BEARING HOUSING BOLTS TIGHTENED'},
    {'date': '11/22/2019', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': "MVR-1 OIL REPLACED,MOTOR FAN CLEANED & IT'S OIL SUMP AND BEARING HOUSING CLEANING DONE.CHECKED LUBRICATION NOZZLE AND FLOW SETTING DONE."},
    {'date': '5/5/2020', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': "MVR-1 OIL REPLACED,MOTOR FAN CLEANED & IT'S OIL SUMP AND BEARING HOUSING CLEANING DONE.CHECKED LUBRICATION NOZZLE AND FLOW SETTING DONE."},
    {'date': '9/3/2020', 'tag_no': 'K1G1M1', 'problem': 'INSPECTION OF COUPLING BUSH', 'action': 'ALL BUSH OF COUPLING REPLACED'},
    {'date': '2/12/2021', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': "MVR-1 OIL REPLACED,MOTOR FAN CLEANED & IT'S OIL SUMP AND BEARING HOUSING CLEANING DONE.CHECKED LUBRICATION NOZZLE AND FLOW SETTING DONE."},
    {'date': '05/07/2021', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'MOTOR BOTH SIDE BEARINGS REPLACED,NEW KLUBER GREASE FILLED,NEW V-SEAL FITTED.'},
    {'date': '7/19/2021', 'tag_no': 'K1G1M1', 'problem': 'MOTOR ALIGNMENT PENDING', 'action': 'MOTOR ALIGNMENT DONE BY SKF ENGINEER GAGAN KUMAR'},
    {'date': '11/18/2021', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'MVR-1 OIL REPLACED,BEARING HOUSING CLEANING DONE.CHECKED OIL NOZZLE AND FLOW SETTING DONE.'},
    {'date': '7/28/2022', 'tag_no': 'K1G1M1', 'problem': 'SERVICING DONE', 'action': 'MVR-1 COUPLING BUSH REPLACED, MOTOR BACK COVER OPENED, CLEANING AND GREASING DONE'},
    {'date': '8/23/2022', 'tag_no': 'K1G1M1', 'problem': 'LUBRICATION OF MVR', 'action': 'MVR-1 OIL REPLACEMENT DONE,OIL SUMP CLEANING DONE'},
    {'date': '9/10/2023', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'GREASING DONE', 'notes': 'PALLAV'},
    {'date': '9/30/2023', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'BOTH MVR OIL REPLCED'},
    {'date': '2/25/2024', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'GREASING DONE', 'notes': 'PALLAV'},
    {'date': '7/8/2024', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'BOTH MVR OIL REPLCED,OIL SUMP CLEANED', 'notes': 'PALLAV,PARAS,PANKAJ,MEHUL'},
    {'date': '11-07-2024', 'tag_no': 'K1G1M1', 'problem': 'MOTOR PREVENTIVCE MAINTENANCE', 'action': 'MOTOR BOTH SIDE BEARINGS REPLACED,V-SEAL REPLACED.', 'notes': 'PALLAV,PARAS,PANKAJ,MEHUL'},
    {'date': '7/17/2024', 'tag_no': 'K1G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'ALIGNMENT DONE,COUPLING BUSH AND COUPLING GUARD FITTED.', 'notes': 'PALLAV,PARAS,PANKAJ'},
    {'date': '03/07/2025', 'tag_no': 'K1G1M1', 'problem': 'MVR -1 OVERHAULING', 'action': 'BEARING HOUSING BOTH SIDE BEARINGS,SHAFT SLEEVE,CARBON SEAL SET,BOTH SIDE LABYRINGTH RING, ALL "O" RINGS,COUPLING BUSHING, STEAM LINE SS HOSE PIPE AND OIL REPLACED WITH NEW ONE. PAINTING DONE IN BEARING HOUSING', 'notes': 'MVR-1 37714 HOURS WORKING. Technicians: DMP,PALLAV,PARAS,PANKAJ,MEHUL,SAHIL'},

    # --- MVR-2 Data ---
    {'date': '4/25/2014', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': "MVR-2 OIL REPLACED,MOTOR FAN CLEANED & IT'S OIL SUMP AND BEARING HOUSING CLEANING DONE.CHECKED LUBRICATION NOZZLE AND FLOW SETTING DONE."},
    {'date': '7/10/2014', 'tag_no': 'K2G1M1', 'problem': 'INSPECTION OF COUPLING BUSH', 'action': 'COUPLING BUSH REPLACED.'},
    {'date': '23-5-16', 'tag_no': 'K2G1M1', 'problem': 'ABNORMAL NOISE OBSERVED IN MVR-2 BEARING HOUSING.', 'action': 'HOWDEN ENGG HAVE DOUBT THAT BEARING MAY BE LOOSED IN BEARING HOUSING DUE TO WORN OUT OF HOUSING. SO WE HAD PROCURED NEW BEARING HOUSING.PLANNED HOWDEN ENGINEER VISIT AT SITE.WE HAD REPLACED FAULTY BEARING HOUSING WITH NEW ONE.REPLACED CARBON RING SET AND SHAFT SLEEVE.REPLACED BOTH SIDE BEARINGS OF MOTOR.OIL REPLACED,BEATHER FILTER AND FILLING FILTER REPLACED,COUPLING BUSH PART REPLACED.DONE ALIGNMENT AND TAKEN TRAIL.WORKING OK.'},
    {'date': '23-5-16', 'tag_no': 'K2G1M1', 'problem': 'OVERHAULING OF MOTOR', 'action': 'MOTOR OVERHAULING DONE'},
    {'date': '3/15/2018', 'tag_no': 'K2G1M1', 'problem': 'VIBRATION PAD FOUND DAMAGE', 'action': 'ALL VIBRATION PAD REPLACE WITH NEW ONE.'},
    {'date': '19/07/2018', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'MVR-2 OIL REPLACED,MOTOR FAN CLEANED & IT\'S OIL SUMP AND BEARING HOUSING CLEANING DONE.CHECKED LUBRICATION NOZZLE AND FLOW SETTING DONE.MVR 2 COUPLING BUSH REPLACED WITH NEW ONE.VIBRATION PAD REPLACED WITH NEW ONE.'},
    {'date': '8/6/2018', 'tag_no': 'K2G1M1', 'problem': 'VACUUM LEAKAGE', 'action': 'MVR-2 DISCHARGE LINE GASKET REPLACED.'},
    {'date': '10/23/2018', 'tag_no': 'K2G1M1', 'problem': 'OIL FILTER FOUND CHOCKED', 'action': 'OIL FILTER REPLACED WITH NEW ONE'},
    {'date': '2/21/2019', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': "MVR-2 OIL REPLACED,MOTOR FAN CLEANED & IT'S OIL SUMP AND BEARING HOUSING CLEANING DONE.CHECKED LUBRICATION NOZZLE AND FLOW SETTING DONE."},
    {'date': '07/08/2019', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'MVR COUPLING BUSHING CHECKED FOUND ONE BUSH DAMAGE SO REPLACED.MVR CIP NOZZLE CLEANED AND ALL GASKET REPLACED.MVR IMPELLER CHECKED FOUND OK.OIL COOLER CLEANED.ALL FOUNDATION BOLTS TIGHTED MOTOR AND BEARING HOUSING BOLTS TIGHTED'},
    {'date': '11/22/2019', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': "MVR-2 OIL REPLACED,MOTOR FAN CLEANED & IT'S OIL SUMP AND BEARING HOUSING CLEANING DONE.CHECKED LUBRICATION NOZZLE AND FLOW SETTING DONE."},
    {'date': '2/26/2020', 'tag_no': 'K2G1M1', 'problem': 'GAUGE BECAME FAULTY', 'action': 'GAUGE REPLACED WITH NEW ONE'},
    {'date': '5/5/2020', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': "MVR-2 OIL REPLACED,MOTOR FAN CLEANED & IT'S OIL SUMP AND BEARING HOUSING CLEANING DONE.CHECKED LUBRICATION NOZZLE AND FLOW SETTING DONE."},
    {'date': '9/3/2020', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'ALL BUSH OF COUPLING REPLACED'},
    {'date': '2/12/2021', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': "MVR-2 OIL REPLACED,MOTOR FAN CLEANED & IT'S OIL SUMP AND BEARING HOUSING CLEANING DONE.CHECKED LUBRICATION NOZZLE AND FLOW SETTING DONE."},
    {'date': '05/07/2021', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'MOTOR BOTH SIDE BEARINGS REPLACED,NEW KLUBER GREASE FILLED,NEW V-SEAL FITTED.'},
    {'date': '7/8/2021', 'tag_no': 'K2G1M1', 'problem': 'OIL LEAKAGE FROM OIL FILTER', 'action': 'OIL LEAKAGE ATTENDED.'},
    {'date': '7/19/2021', 'tag_no': 'K2G1M1', 'problem': 'MOTOR ALIGNMENT PENDING', 'action': 'MOTOR ALIGNMENT DONE BY SKF ENGINEER GAGAN KUMAR'},
    {'date': '11/18/2021', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'MVR-1 OIL REPLACED,BEARING HOUSING CLEANING DONE.CHECKED OIL NOZZLE AND FLOW SETTING DONE.'},
    {'date': '7/28/2022', 'tag_no': 'K2G1M1', 'problem': 'SERVICING DONE', 'action': 'MVR-2 COUPLING BUSH REPLACED, MOTOR BACK COVER OPENED, CLEANING AND GREASING DONE'},
    {'date': '8/23/2022', 'tag_no': 'K2G1M1', 'problem': 'LUBRICATION OF MVR', 'action': 'MVR-2 OIL REPLACEMENT DONE,OIL SUMP CLEANING DONE'},
    {'date': '2/9/2023', 'tag_no': 'K2G1M1', 'problem': 'OIL HOSE PIPE LEAKAGE', 'action': 'OIL PUMP 2NOS. HOSE PIPE REPLACED'},
    {'date': '9/10/2023', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'GREASING DONE', 'notes': 'PALLAV'},
    {'date': '9/30/2023', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'BOTH MVR OIL REPLCED'},
    {'date': '2/25/2024', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'GREASING DONE', 'notes': 'PALLAV'},
    {'date': '7/8/2024', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'MVR OIL REPLCED,OIL SUMP CLEANED', 'notes': 'PALLAV,PARAS,PANKAJ,MEHUL'},
    {'date': '11-07-2024', 'tag_no': 'K2G1M1', 'problem': 'MOTOR PREVENTIVCE MAINTENANCE', 'action': 'MOTOR BOTH SIDE BEARINGS REPLACED,V-SEAL REPLACED.', 'notes': 'PALLAV,PARAS,PANKAJ,MEHUL'},
    {'date': '7/17/2024', 'tag_no': 'K2G1M1', 'problem': 'PREVENTIVE MAINTENANCE', 'action': 'ALIGNMENT DONE,COUPLING BUSH AND COUPLING GUARD FITTED.', 'notes': 'PALLAV,PARAS,PANKAJ'},
    {'date': '03/07/2025', 'tag_no': 'K2G1M1', 'problem': 'MVR -2 OVERHAULING', 'action': 'SPARE BEARING HOUSING FITTED INSTEAD OF EXISTING BEARING HOUSING BECAUSE ONE ALLEN BOLT OF SIDE COVER WAS NOT OPEN,BEARING HOUSING BOTH SIDE BEARINGS,SHAFT SLEEVE,CARBON SEAL SET,BOTH SIDE LABYRINGTH RING, ALL "O" RINGS, COUPLING BUSHING, AND OIL REPLACED WITH NEW ONE. PAINTING DONE IN BEARING HOUSING', 'notes': 'MVR-2 49256 HOURS RUNNING. Technicians: DMP,PALLAV,PARAS,PANKAJ,MEHUL,SAHIL'},
]

def parse_date_string(date_str):
    date_str = date_str.upper().replace('TO', '-').replace(' ', '')
    match = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', date_str)
    if not match:
        match = re.search(r'(\d{1,2}[-]\d{1,2}[-]\d{2,4})', date_str)
    if match:
        date_part = match.group(1).replace('-', '/')
        for fmt in ('%m/%d/%Y', '%d/%m/%Y', '%m/%d/%y', '%d/%m/%y'):
            try:
                return datetime.strptime(date_part, fmt)
            except ValueError:
                continue
    print(f"    - WARNING: Could not parse date '{date_str}'.")
    return None

def run():
    print("Starting data import script...")

    try:
        default_user = User.objects.filter(is_superuser=True).first()
        if not default_user:
            print("\nERROR: No superuser. Create one with 'python manage.py createsuperuser'")
            return
        print(f"Default user for records without a technician: {default_user.username}")
    except Exception as e:
        print(f"An error occurred getting the user: {e}")
        return

    for item in EQUIPMENT_DATA:
        equipment, created = Equipment.objects.get_or_create(
            equipment_id=item['tag_no'],
            defaults={'name': item['name'], 'location': item['location']}
        )
        if created:
            print(f"  -> CREATED Equipment: {equipment.name}")

    for record_data in MAINTENANCE_DATA:
        try:
            if not record_data.get('tag_no'):
                print(f"\nSKIPPING record from date {record_data['date']} due to missing TAG NO.")
                continue

            # Handle edge case where tag no is MVR 2 instead of K2G1M1
            tag_no = record_data['tag_no']
            if tag_no == 'MVR 2':
                tag_no = 'K2G1M1'
            
            equipment_obj = Equipment.objects.get(equipment_id=tag_no)
            
            date_obj = parse_date_string(record_data['date'])
            if not date_obj:
                continue

            maint_type = 'Preventive' if 'PREVENTIVE' in record_data['problem'].upper() else 'Corrective'
            
            # Use problem description and date to check for existence
            record, created = MaintenanceRecord.objects.get_or_create(
                equipment=equipment_obj,
                problem_description=record_data['problem'],
                date_performed__date=date_obj.date(),
                defaults={
                    'corrective_action': record_data['action'],
                    'maintenance_type': maint_type,
                    'notes': record_data.get('notes', ''), # Safely get notes if they exist
                    'date_performed': date_obj, # Set the full datetime object
                }
            )
            
            if created:
                print(f"  -> CREATED Record for {equipment_obj.name} on {date_obj.date()}")

                # --- NEW TECHNICIAN LOGIC ---
                technician_list = []
                # Always assign the default user if they are the only one available
                technician_list.append(default_user)
                
                notes_text = record_data.get('notes', '')
                if notes_text:
                    # Find all names, split by comma or space, and filter out noise
                    names = [name.strip().lower() for name in re.split(r'[, ]+', notes_text) if len(name.strip()) > 2 and not name.strip().lower() == 'technicians:']
                    
                    found_technicians = []
                    for name in names:
                        try:
                            # Find a user with that username (case-insensitive)
                            user = User.objects.get(username__iexact=name)
                            if user not in found_technicians:
                                found_technicians.append(user)
                        except User.DoesNotExist:
                            print(f"    - WARNING: Technician '{name}' not found in database. Skipping.")
                    
                    # If we found specific technicians, use them. Otherwise, it will just be the default user.
                    if found_technicians:
                        technician_list = found_technicians

                record.technicians.set(technician_list) # .set() is the correct way to add M2M relations
                print(f"     ... assigned technicians: {[user.username for user in technician_list]}")

        except Equipment.DoesNotExist:
            print(f"\nERROR: Equipment with TAG NO '{record_data.get('tag_no')}' not found. Skipping record.")
        except Exception as e:
            print(f"\nAn unexpected error occurred for record {record_data}: {e}")

    print("\nData import script finished.")

if __name__ == '__main__':
    run()