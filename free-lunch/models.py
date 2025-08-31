from sqlalchemy import Column, Integer, String, DateTime, Numeric, ForeignKey, Table, Boolean
from sqlalchemy.orm import declarative_base, relationship, DeclarativeBase
import json


class Base(DeclarativeBase):
    def __repr__(self):
        cols = []
        for col in self.__table__.columns.keys():
            cols.append(f"{col}={getattr(self, col)}")
        return f"<{self.__class__.__name__}({', '.join(cols)})>"


Dishes_Checks = Table(
    'dishes_checks',
    Base.metadata,
    Column('dish_id', Integer, ForeignKey('dishes.id', ondelete='CASCADE'), primary_key=True),
    Column('check_id', Integer, ForeignKey('checks.id', ondelete='CASCADE'), primary_key=True),
    Column('quantity', Numeric, nullable=False, default=0)
)


class Guests(Base):
    __tablename__ = 'guests'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    tel = Column(String)
    counter = Column(Integer, default=0, nullable=False)
    
    consent_date = Column(DateTime, nullable=True)

    checks = relationship("Checks", back_populates="guest", cascade="all, delete-orphan")
    coupons = relationship("Coupons", back_populates="guest", cascade="all, delete-orphan")

    def to_json(self):
        return {
            'id': self.id,
            'name': self.name,
            'tel': self.tel,
            'counter': self.counter,
            'checks': [check.to_json() for check in self.checks]
        }


class Checks(Base):
    __tablename__ = 'checks'
    id = Column(Integer, primary_key=True)
    number = Column(String)
    date = Column(DateTime)
    sum = Column(Numeric(12, 2))
    cash_server_id = Column(Integer)
    cash_server_name = Column(String)
    guest_id = Column(Integer, ForeignKey('guests.id'))
    guest = relationship("Guests", back_populates="checks")
    dishes = relationship('Dishes', secondary='dishes_checks', back_populates="checks", cascade="all, delete")

    def to_json(self):
        return {
            'id': self.id,
            'name': self.name,
            'date': self.date,
            'sum': self.sum,
            'guest_id': self.guest_id,
            'dishes': [dish.to_json() for dish in self.dishes]
        }


class Dishes(Base):
    __tablename__ = 'dishes'
    id = Column(Integer, primary_key=True)
    code = Column(String)
    name = Column(String)
    is_lunch = Column(Boolean, default=False, nullable=False)
    checks = relationship("Checks", secondary='dishes_checks', back_populates="dishes")

    def to_json(self):
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'checks': [check.name for check in self.checks]
        }


class Coupons(Base):
    __tablename__ = 'coupons'
    id = Column(Integer, primary_key=True)
    status = Column(String, default='available')
    date_released = Column(DateTime)
    expiration_date = Column(DateTime, nullable=True)
    date_used = Column(DateTime, nullable=True)
    guest_id = Column(Integer, ForeignKey('guests.id'))
    guest = relationship("Guests", back_populates="coupons")

    def to_json(self):
        return {
            'id': self.id,
            'status': self.status,
            'date_released': self.date_released,
            'expiration_date': self.expiration_date,
            'date_used': self.date_used,
            'guest_id': self.guest_id
        }
    
class AdminUser(Base):
    __tablename__ = 'admin_users'
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    password = Column(String(120), nullable=False) 

    def __repr__(self):
        return f'<AdminUser {self.username}>'