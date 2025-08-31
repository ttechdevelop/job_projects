import configparser
from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import sessionmaker, joinedload
from models import Base, Guests, Checks, Dishes_Checks, Dishes

DB_FILE = 'database.db'
CONFIG_FILE = 'config.ini'

def run_fix():
   
    print("--- Starting counter synchronization script (v3) ---")

    engine = create_engine(f"sqlite:///{DB_FILE}")
    Session = sessionmaker(bind=engine)

    config = configparser.ConfigParser()
    if not config.read(CONFIG_FILE, encoding='utf-8'):
        print(f"Error: Config file '{CONFIG_FILE}' not found or is empty.")
        return
        
    promo_counter_limit = config.getint('Promotion', 'counter', fallback=10)
    print(f"Promotion counter limit set to: {promo_counter_limit}")
    
    with Session() as session:
        result = session.scalars(
            select(Guests).options(
                joinedload(Guests.checks).joinedload(Checks.dishes)
            )
        ).unique().all()
        
        guests = list(result)
        print(f"\nFound {len(guests)} unique guests to process.")
        
        updated_count = 0
        for guest in guests:
            print(f"\n--- Processing Guest ID: {guest.id} ({guest.tel}) ---")
            
            total_lunches = 0
            if not guest.checks:
                 print("  - This guest has no checks.")
            
            for check in guest.checks:
                lunches_in_check = 0
                for dish in check.dishes:
                    if dish.is_lunch:
                        quantity_result = session.execute(
                            select(Dishes_Checks.c.quantity)
                            .where(Dishes_Checks.c.check_id == check.id)
                            .where(Dishes_Checks.c.dish_id == dish.id)
                        ).scalar_one_or_none()
                        
                        if quantity_result is not None:
                            lunches_in_check += int(quantity_result)
                
                if lunches_in_check > 0:
                    print(f"  - Check ID {check.id} ({check.date.strftime('%Y-%m-%d')}): Found {lunches_in_check} lunch(es).")
                total_lunches += lunches_in_check

            print(f"  => Total calculated lunches for this guest: {total_lunches}")
            
            correct_counter = int(total_lunches % promo_counter_limit)
            
            print(f"  => Current DB counter: {guest.counter}")
            print(f"  => Correct counter should be: {correct_counter} (derived from {total_lunches} % {promo_counter_limit})")
            
            if guest.counter != correct_counter:
                print(f"  -!-> MISMATCH FOUND. Updating counter in DB from {guest.counter} to {correct_counter}.")
                guest.counter = correct_counter
                updated_count += 1
            else:
                print("  -OK-> Counter is already correct.")


        if updated_count > 0:
            print(f"\nCommitting changes for {updated_count} guests...")
            session.commit()
            print("[SUCCESS] Database has been updated.")
        else:
            print("\n[INFO] All guest counters are already synchronized. No changes were made.")

if __name__ == '__main__':
    run_fix()