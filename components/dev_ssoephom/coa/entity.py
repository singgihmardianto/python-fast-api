import enum
from sqlalchemy import Column, String, TIMESTAMP, Integer, Enum, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship, backref
from sqlalchemy.ext.declarative import declarative_base
from dev_ssoephom.abstract.GenericEntity import Generic_Visibility

Base = declarative_base()
metadata = Base.metadata


class Account_Type(enum.Enum):
    ASSET = "assets"  # aset lancar
    RECEIVABLE = "receivables"  # piutang usaha
    INVENTORY = "inventory"  # persediaan
    PREPAID_EXPENSE = "prepaid_expense"  # biaya dibayar dimuka
    AMORTIZATION = "amortization"  # amortisasi / penyusutan asset
    NON_CURRENT_ASSET = "non_current_asset"  # aset tidak lancar
    OTHER_ASSET = "other_asset"  # aset lainnya
    LIABILITIY = "liabilities"  # kewajiban lancar
    PAYABLE = "payable"  # hutang
    ACCRUED_COMPENSATION = "accrued_compensation"  # pembayaran dimuka
    ACCRUED_TAXES = "accrued_taxes"  # pajak masukan
    LONG_TERM_DEBT = "long_term_debt"  # hutang jangka panjang
    NON_CURRENT_LIABILITY = "non_current_liability"  # kewajiban tidak lancar
    EQUITY = "equity"  # ekuitas
    PROFITLOSS = "profitloss"  # laba rugi
    CURRENT_PROFITLOSS = "current_profitloss"  # laba rugi berjalan
    PRIVE = "prive"  # prive
    REVENUE = "revenue"  # pendapatan
    COGS = "cogs"  # hpp
    EXPENSES = "expenses"  # biaya
    OPERATING_EXPENSES = "operating_expenses"  # biaya operasional
    MARKETING_EXPENSES = "marketing_expenses"  # biaya marketing
    TAX_EXPENSES = "tax_expenses"  # biaya pajak
    ADMIN_EXPENSES = "admin_expenses"  # biaya administrasi
    OTHER_EXPENSES = "other_expenses"  # biaya lainnya
    OTHER_REVENUE = "other_revenue"  # pendapatan lainnya


class Coa(Base):
    __tablename__ = "coa"

    id = Column(Integer, primary_key=True)
    parent_id = Column(Integer, ForeignKey("coa.id"))
    key = Column(String(70), nullable=False, comment="Required coa key")

    name = Column(String)
    description = Column(Text)
    account_type = Column(
        Enum(Account_Type),
        comment="Required account category",
    )
    children = relationship("Coa", backref=backref("parent", remote_side=[id]))
    visibility = Column(Enum(Generic_Visibility), default=Generic_Visibility.VISIBLE)

    # Log data
    create_at = Column(TIMESTAMP, server_default=func.now())
    update_at = Column(TIMESTAMP, server_default=func.now(), server_onupdate=func.now())
    delete_at = Column(TIMESTAMP, nullable=True)
