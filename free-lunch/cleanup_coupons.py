import logging
import os
from datetime import datetime
from sqlalchemy import create_engine, select, update
from sqlalchemy.orm import sessionmaker
from models import Coupons
import configparser

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, 'database.db')
CONFIG_FILE = os.path.join(BASE_DIR, 'config.ini')
LOG_DIR = os.path.join(BASE_DIR, 'log')
LOG_FILE = os.path.join(LOG_DIR, 'cleanup.log')

os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def run_cleanup():
    """
    Находит все просроченные купоны со статусом 'available'
    и меняет их статус на 'inactive'.
    """
    logging.info("--- Starting coupon cleanup script ---")
    
    # Проверяем, что файл БД существует
    if not os.path.exists(DB_FILE):
        logging.critical(f"Database file not found at {DB_FILE}. Aborting.")
        return

    engine = create_engine(f"sqlite:///{DB_FILE}")
    Session = sessionmaker(bind=engine)
    
    now = datetime.now()
    
    with Session.begin() as session:
        try:
            # 1. Находим ID всех купонов, которые нужно деактивировать
            expired_coupons_ids_query = select(Coupons.id).where(
                Coupons.status == 'available',
                Coupons.expiration_date < now
            )
            coupon_ids_to_update = session.scalars(expired_coupons_ids_query).all()
            
            if not coupon_ids_to_update:
                logging.info("No expired 'available' coupons found. Cleanup finished.")
                return

            logging.info(f"Found {len(coupon_ids_to_update)} expired coupons to update: {coupon_ids_to_update}")
            
            # 2. Выполняем обновление статуса одним запросом
            update_query = (
                update(Coupons)
                .where(Coupons.id.in_(coupon_ids_to_update))
                .values(status='inactive')
            )
            result = session.execute(update_query)
            
            logging.info(f"Successfully updated {result.rowcount} coupons to 'inactive' status.")
            
        except Exception as e:
            logging.error(f"An error occurred during cleanup: {e}", exc_info=True)
if __name__ == '__main__':
    run_cleanup()