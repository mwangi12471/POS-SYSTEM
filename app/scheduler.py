from apscheduler.schedulers.background import BackgroundScheduler
from datetime import date, timedelta, datetime

scheduler = BackgroundScheduler()
_app = None

def auto_open_session():
    if not _app:
        return
    with _app.app_context():
        from app import db
        from app.models.day_session import DaySession
        from app.models.stock_entry import StockEntry
        from app.models.product import Product
        from app.models.session_settings import SessionSettings

        s = SessionSettings.query.first()
        if not s or not s.auto_open:
            return

        today = date.today()
        existing = DaySession.query.filter_by(date=today).first()
        if existing:
            return

        session = DaySession(date=today, opened_by=None)
        db.session.add(session)
        db.session.flush()

        prev_date    = today - timedelta(days=1)
        prev_session = DaySession.query.filter_by(date=prev_date).first()
        products     = Product.query.order_by(Product.department_id, Product.name).all()

        for product in products:
            opening = 0.0
            if prev_session:
                prev_entry = StockEntry.query.filter_by(
                    session_id=prev_session.id,
                    product_id=product.id
                ).first()
                if prev_entry:
                    opening = prev_entry.closing_stock or 0.0
            entry = StockEntry(
                session_id     = session.id,
                product_id     = product.id,
                opening_stock  = opening,
                price_per_unit = product.price
            )
            entry.calculate()
            db.session.add(entry)

        db.session.commit()
        print(f'[Scheduler] Auto-opened session for {today}')

def auto_lock_session():
    if not _app:
        return
    with _app.app_context():
        from app import db
        from app.models.day_session import DaySession
        from app.models.session_settings import SessionSettings

        s = SessionSettings.query.first()
        if not s or not s.auto_lock:
            return

        today   = date.today()
        session = DaySession.query.filter_by(date=today, is_closed=False).first()
        if not session:
            return

        session.is_closed = True
        session.closed_at = datetime.utcnow()
        db.session.commit()
        print(f'[Scheduler] Auto-locked session for {today}')

def start_scheduler(app):
    global _app
    _app = app

    if scheduler.running:
        return

    with app.app_context():
        from app.models.session_settings import SessionSettings
        s = SessionSettings.get()

    # Schedule open job using settings from DB — re-reads every minute
    scheduler.add_job(
        func=auto_open_session,
        trigger='cron',
        hour='*',
        minute='*',
        id='auto_open',
        replace_existing=True
    )

    scheduler.add_job(
        func=auto_lock_session,
        trigger='cron',
        hour='*',
        minute='*',
        id='auto_lock',
        replace_existing=True
    )

    scheduler.start()
    print('[Scheduler] Started — checking every minute.')