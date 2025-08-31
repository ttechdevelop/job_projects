from sqlalchemy import Column, Integer, String, ForeignKey, Numeric, Table, DateTime, Date, BigInteger
from sqlalchemy.orm import declarative_base, relationship
from werkzeug.security import generate_password_hash, check_password_hash

SettingsBase = declarative_base()

USERS_TEMPLATES = Table(
    'users_templates',
    SettingsBase.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('template_id', Integer, ForeignKey('templates.id'), primary_key=True)
)


class USERS_ROLES(SettingsBase):
    __tablename__ = 'users_roles'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    deleted = Column(Integer, nullable=False, default=0)
    users = relationship(
        "USERS",
        foreign_keys="USERS.role_id",
        back_populates='role'
    )

    def to_json(self):
        return {
            "id": self.id,
            "name": self.name,
            "deleted": self.deleted
        }


class USERS(SettingsBase):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=True)
    deleted = Column(Integer, nullable=False, default=0)
    password_hash = Column(String, nullable=True)

    role_id = Column(Integer, ForeignKey('users_roles.id'), nullable=True)
    role = relationship(
        "USERS_ROLES",
        foreign_keys=role_id,
        back_populates='users',
        post_update=True
    )

    templates = relationship(
        "TEMPLATES",
        secondary=USERS_TEMPLATES,
        back_populates="users"
    )

    def __init__(self, name='', password='', role=None, deleted=0):
        self.name = name
        self.password_hash = generate_password_hash(password)
        self.role_id = role
        self.deleted = deleted

    def __repr__(self):
        return self.name

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_json(self):
        return {
            'id': self.id,
            'name': self.name,
            'deleted': self.deleted,
            'role': self.role.to_json() if self.role else None,
            'templates': [template.to_json() for template in self.templates]
        }


class TEMPLATES(SettingsBase):
    __tablename__ = 'templates'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=True)

    department_id = Column(Integer, nullable=True)
    sunit_id = Column(Integer, nullable=True)

    users = relationship(
        "USERS",
        secondary=USERS_TEMPLATES,
        back_populates="templates"
    )

    items = relationship(
        "ITEMS",
        back_populates="templates",
        cascade="all, delete-orphan"
    )

    def to_json(self):
        return {
            'id': self.id,
            'name': self.name,
            'users': [{'id': user.id, 'name': user.name} for user in self.users],
            'items': [item.id for item in self.items],
            'department_id': self.department_id,
            'sunit_id': self.sunit_id
        }


class ITEMS(SettingsBase):
    __tablename__ = 'items'
    id = Column(Integer, primary_key=True)
    goods_id = Column(Integer, nullable=True)
    department_id = Column(Integer, nullable=True)
    template_id = Column(Integer, ForeignKey('templates.id'), nullable=True)
    templates = relationship(
        "TEMPLATES",
        foreign_keys="ITEMS.template_id",
        back_populates='items',
        post_update=True
    )
    munit_id = Column(Integer, nullable=True)
    amount = Column(Numeric, nullable=True)

    def to_json(self):
        return {
            'id': self.id,
            'goods_id': self.goods_id,
            'template_id': self.template_id,
            'templates': self.templates.name if self.templates else None,
            'munit_id': self.munit_id,
            'department_id': self.department_id,
            'amount': self.amount
        }


class ORDERS(SettingsBase):
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True)
    rid = Column(Integer, nullable=True)
    date = Column(Date, nullable=True)
    agent_id = Column(Integer, nullable=True)
    department_id = Column(Integer, nullable=True)

    def to_json(self):
        return {
            'id': self.id,
            'rid': self.rid,
            'date': self.date,
            'agent_id': self.agent_id,
            'department_id': self.department_id
        }


CHANNELS_DEPARTMENTS = Table(
    'channels_departments',
    SettingsBase.metadata,
    Column('channel_id', BigInteger, ForeignKey('tg_channels.channel_id'), primary_key=True),
    Column('department_id', Integer, primary_key=True)
)


class TG_CHANNELS(SettingsBase):
    __tablename__ = 'tg_channels'
    channel_id = Column(BigInteger, primary_key=True)
    channel_name = Column(String, nullable=True)
    channel_type = Column(String, nullable=True)

    def to_json(self):
        return {
            'channel_id': self.channel_id,
            'channel_name': self.channel_name,
            'channel_type': self.channel_type
        }



class DBSTATUS(SettingsBase):
    __tablename__ = 'dbstatus'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=True)
    last_update = Column(DateTime, nullable=True)
    # НОВОЕ ПОЛЕ для хранения статуса 'idle' или 'processing'
    status = Column(String, nullable=False, default='idle')

    def to_json(self):
        return {
            'id': self.id,
            'name': self.name,
            # Добавил проверку, чтобы не было ошибки, если last_update еще не установлен
            'last_update': self.last_update.strftime('%Y-%m-%d %H:%M:%S') if self.last_update else None,
            # Добавляем статус в JSON-ответ
            'status': self.status
        }
