from sqlalchemy import Column, Integer, String, ForeignKey, Double, Numeric, Table
from sqlalchemy.orm import declarative_base, relationship

SH5Base = declarative_base()

GOODS_MUNITS = Table(
    'goods_munits',
    SH5Base.metadata,
    Column('goods_rid', Integer, ForeignKey('goods.rid'), primary_key=True),
    Column('munit_rid', Integer, ForeignKey('munit.rid'), primary_key=True)
)


class GOODS_GROUPS(SH5Base):
    __tablename__ = 'goods_groups'
    rid = Column(Integer, primary_key=True)
    guid = Column(String, nullable=True)
    name = Column(String, nullable=True)

    parentRId = Column(Integer, ForeignKey('goods_groups.rid'), nullable=True)
    parent = relationship(
        "GOODS_GROUPS",
        remote_side=rid,
        back_populates='children_groups',
        post_update=True
    )
    children_groups = relationship(
        "GOODS_GROUPS",
        foreign_keys='GOODS_GROUPS.parentRId',
        back_populates='parent',
        cascade="all, delete-orphan"
    )

    goods = relationship(
        "GOODS",
        foreign_keys='GOODS.group_rid',
        back_populates='group'
    )

    def __repr__(self):
        return f'{self.rid} - {self.name}'

    def to_json(self):
        return {
            'rid': self.rid,
            'guid': self.guid,
            'name': self.name,
            'prid': self.parentRId
        }

    def from_json(self, data=None):
        self.rid = data['rid'] if 'rid' in data else None
        self.guid = data['guid'] if 'guid' in data else None
        self.name = data['name'] if 'name' in data else None
        self.parentRId = data['prid'] if 'prid' in data else None
        return self


class GOODS_CATEGORIES(SH5Base):
    __tablename__ = 'goods_categories'
    rid = Column(Integer, primary_key=True)
    guid = Column(String, nullable=True)
    name = Column(String, nullable=True)

    goods = relationship(
        "GOODS",
        foreign_keys='GOODS.category_rid',
        back_populates='category'
    )

    def __repr__(self):
        return f'{self.rid} - {self.name}'

    def to_json(self):
        return {
            'rid': self.rid,
            'guid': self.guid,
            'name': self.name,
        }

    def from_json(self, data=None):
        self.rid = data['rid'] if 'rid' in data else None
        self.guid = data['guid'] if 'guid' in data else None
        self.name = data['name'] if 'name' in data else None
        return self


class GOODS_BCATEGORIES(SH5Base):
    __tablename__ = 'goods_bcategories'
    rid = Column(Integer, primary_key=True)
    guid = Column(String, nullable=True)
    name = Column(String, nullable=True)

    goods = relationship(
        "GOODS",
        foreign_keys='GOODS.bcategory_rid',
        back_populates='bcategory'
    )

    def __repr__(self):
        return f'{self.rid} - {self.name}'

    def to_json(self):
        return {
            'rid': self.rid,
            'guid': self.guid,
            'name': self.name,
        }

    def from_json(self, data=None):
        self.rid = data['rid'] if 'rid' in data else None
        self.guid = data['guid'] if 'guid' in data else None
        self.name = data['name'] if 'name' in data else None
        return self


class MUNIT(SH5Base):
    __tablename__ = 'munit'
    rid = Column(Integer, primary_key=True)
    guid = Column(String, nullable=True)
    name = Column(String, nullable=True)
    ratio = Column(Double, nullable=True)

    goods = relationship(
        "GOODS",
        secondary=GOODS_MUNITS,
        back_populates="munits"
    )

    mgroupRid = Column(Integer, ForeignKey('mgroup.rid'), nullable=True)
    mgroup = relationship(
        "MGROUP",
        foreign_keys=mgroupRid,
        back_populates='munits',
        post_update=True
    )

    def __repr__(self):
        return f'{self.rid} - {self.name}'

    def to_json(self):
        return {
            'rid': self.rid,
            'guid': self.guid,
            'name': self.name,
            'ratio': self.ratio,
            'mgroupRid': self.mgroupRid
        }

    def from_json(self, data=None):
        self.rid = data['rid'] if 'rid' in data else None
        self.guid = data['guid'] if 'guid' in data else None
        self.name = data['name'] if 'name' in data else None
        self.ratio = data['ratio'] if 'ratio' in data else None
        self.mgroupRid = data['mgroupRid'] if 'mgroupRid' in data else None
        return self


class MGROUP(SH5Base):
    __tablename__ = 'mgroup'
    rid = Column(Integer, primary_key=True)
    guid = Column(String, nullable=True)
    name = Column(String, nullable=True)

    munits = relationship(
        "MUNIT",
        foreign_keys=MUNIT.mgroupRid,
        back_populates='mgroup'
    )

    base_unit_rid = Column(Integer, ForeignKey('munit.rid'), nullable=True)
    base_unit = relationship(
        "MUNIT",
        foreign_keys=base_unit_rid
    )

    def __repr__(self):
        return f'{self.rid} - {self.name}'

    def to_json(self):
        return {
            'rid': self.rid,
            'guid': self.guid,
            'name': self.name,
            'base_unit_rid': self.base_unit_rid
        }

    def from_json(self, data=None):
        self.rid = data['rid'] if 'rid' in data else None
        self.guid = data['guid'] if 'guid' in data else None
        self.name = data['name'] if 'name' in data else None
        self.base_unit_rid = data['base_unit_rid'] if 'base_unit_rid' in data else None
        return self


class GOODS(SH5Base):
    __tablename__ = 'goods'
    rid = Column(Integer, primary_key=True)
    guid = Column(String, nullable=True)
    name = Column(String, nullable=True)

    measure_calories = Column(Integer, nullable=True)
    proteins = Column(Double, nullable=True)
    fats = Column(Double, nullable=True)
    carbohydrates = Column(Double, nullable=True)
    calories = Column(Integer, nullable=True)
    buy_price = Column(Numeric, nullable=True)
    sell_price = Column(Numeric, nullable=True)

    munits = relationship(
        "MUNIT",
        secondary=GOODS_MUNITS,
        back_populates="goods"
    )

    measure_rid = Column(Integer, ForeignKey('munit.rid'), nullable=True)
    measure = relationship(
        "MUNIT",
        foreign_keys=measure_rid
    )
    reports_measure_rid = Column(Integer, ForeignKey('munit.rid'), nullable=True)
    reports_measure = relationship(
        "MUNIT",
        foreign_keys=reports_measure_rid
    )
    order_measure_rid = Column(Integer, ForeignKey('munit.rid'), nullable=True)
    order_measure = relationship(
        "MUNIT",
        foreign_keys=order_measure_rid
    )
    docs_measure_rid = Column(Integer, ForeignKey('munit.rid'), nullable=True)
    docs_measure = relationship(
        "MUNIT",
        foreign_keys=docs_measure_rid
    )
    set_measure_rid = Column(Integer, ForeignKey('munit.rid'), nullable=True)
    set_measure = relationship(
        "MUNIT",
        foreign_keys=set_measure_rid
    )

    category_rid = Column(Integer, ForeignKey('goods_categories.rid'), nullable=True)
    category = relationship(
        "GOODS_CATEGORIES",
        foreign_keys=category_rid,
        back_populates='goods',
        post_update=True
    )

    bcategory_rid = Column(Integer, ForeignKey('goods_bcategories.rid'), nullable=True)
    bcategory = relationship(
        "GOODS_BCATEGORIES",
        foreign_keys=bcategory_rid,
        back_populates='goods',
        post_update=True
    )

    group_rid = Column(Integer, ForeignKey('goods_groups.rid'), nullable=True)
    group = relationship(
        "GOODS_GROUPS",
        foreign_keys=group_rid,
        back_populates='goods',
        post_update=True
    )

    def __repr__(self):
        return f'{self.rid} - {self.name}'

    def to_json(self):
        return {
            'rid': self.rid,
            'guid': self.guid,
            'name': self.name,
            'measure_calories': self.measure_calories,
            'proteins': self.proteins,
            'fats': self.fats,
            'carbohydrates': self.carbohydrates,
            'calories': self.calories,
            'buy_price': self.buy_price,
            'sell_price': self.sell_price,
            'measure_rid': self.measure_rid,
            'measure': self.measure.to_json() if self.measure_rid else None,
            'reports_measure_rid': self.reports_measure_rid,
            'order_measure_rid': self.order_measure_rid,
            'order_measure': self.order_measure.to_json() if self.order_measure_rid else None,
            'docs_measure_rid': self.docs_measure_rid,
            'set_measure_rid': self.set_measure_rid,
            'category_rid': self.category_rid,
            'category_name': self.category.name if self.category else None,
            'bcategory_rid': self.bcategory_rid,
            'bcategory_name': self.bcategory.name if self.bcategory else None,
            'group_rid': self.group_rid,
            'group_name': self.group.name if self.group else None,
            'munits': [munit.to_json() for munit in self.munits]
        }

    def from_json(self, data=None):
        self.rid = data['rid'] if 'rid' in data else None
        self.guid = data['guid'] if 'guid' in data else None
        self.name = data['name'] if 'name' in data else None
        self.measure_calories = data['measure_calories'] if 'measure_calories' in data else None
        self.proteins = data['proteins'] if 'proteins' in data else None
        self.fats = data['fats'] if 'fats' in data else None
        self.carbohydrates = data['carbohydrates'] if 'carbohydrates' in data else None
        self.calories = data['calories'] if 'calories' in data else None
        self.buy_price = data['buy_price'] if 'buy_price' in data else None
        self.sell_price = data['sell_price'] if 'sell_price' in data else None
        self.measure_rid = data['measure_rid'] if 'measure_rid' in data else None
        self.measure = data['measure'] if 'measure' in data else None
        self.reports_measure_rid = data['reports_measure_rid'] if 'reports_measure_rid' in data else None
        self.order_measure_rid = data['order_measure_rid'] if 'order_measure_rid' in data else None
        self.docs_measure_rid = data['docs_measure_rid'] if 'docs_measure_rid' in data else None
        self.set_measure_rid = data['set_measure_rid'] if 'set_measure_rid' in data else None
        self.category_rid = data['category_rid'] if 'category_rid' in data else None
        self.bcategory_rid = data['bcategory_rid'] if 'bcategory_rid' in data else None
        self.group_rid = data['group_rid'] if 'group_rid' in data else None
        return self


class SUNITS(SH5Base):
    __tablename__ = 'sunits'
    rid = Column(Integer, primary_key=True)
    guid = Column(String, nullable=True)
    name = Column(String, nullable=True)

    def __repr__(self):
        return f'{self.rid} - {self.name}'

    def to_json(self):
        return {
            'rid': self.rid,
            'guid': self.guid,
            'name': self.name,
        }

    def from_json(self, data=None):
        self.rid = data['rid'] if 'rid' in data else None
        self.guid = data['guid'] if 'guid' in data else None
        self.name = data['name'] if 'name' in data else None
        return self


class DIVISIONS(SH5Base):
    __tablename__ = 'divisions'
    rid = Column(Integer, primary_key=True)
    guid = Column(String, nullable=True)
    name = Column(String, nullable=True)
    license = Column(String, nullable=True)

    departments = relationship(
        "DEPARTMENTS",
        foreign_keys='DEPARTMENTS.division_rid',
        back_populates='division'
    )

    def __repr__(self):
        return f'{self.rid} - {self.name}'

    def to_json(self):
        return {
            'rid': self.rid,
            'guid': self.guid,
            'name': self.name,
            'license': self.license
        }

    def from_json(self, data=None):
        self.rid = data['rid'] if 'rid' in data else None
        self.guid = data['guid'] if 'guid' in data else None
        self.name = data['name'] if 'name' in data else None
        self.license = data['license'] if 'license' in data else None
        return self


class DEPARTMENTS(SH5Base):
    __tablename__ = 'departments'
    rid = Column(Integer, primary_key=True)
    guid = Column(String, nullable=True)
    name = Column(String, nullable=True)
    division_rid = Column(Integer, ForeignKey('divisions.rid'), nullable=True)
    division = relationship(
        "DIVISIONS",
        foreign_keys=division_rid,
        back_populates='departments',
        post_update=True
    )

    def __repr__(self):
        return f'{self.rid} - {self.name}'

    def to_json(self):
        return {
            'rid': self.rid,
            'guid': self.guid,
            'name': self.name,
            'division_rid': self.division_rid
        }

    def from_json(self, data=None):
        self.rid = data['rid'] if 'rid' in data else None
        self.guid = data['guid'] if 'guid' in data else None
        self.name = data['name'] if 'name' in data else None
        self.division_rid = data['division_rid'] if 'division_rid' in data else None
        return self
