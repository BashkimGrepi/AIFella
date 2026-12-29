import pytest
from app.db.base import NAMING_CONVENTION, Base
from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    MetaData,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
)


@pytest.fixture
def model_tables():
    class Parent(Base):
        __tablename__ = "test_base_parents"

        id: Mapped[int] = mapped_column(primary_key=True)

    class Child(Base):
        __tablename__ = "test_base_children"

        id: Mapped[int] = mapped_column(primary_key=True)

        parent_id: Mapped[int] = mapped_column(
            ForeignKey("test_base_parents.id"),
        )

        email: Mapped[str] = mapped_column(
            String(255),
            unique=True,
            index=False,
        )

        age: Mapped[int] = mapped_column()

        __table_args__ = (
            CheckConstraint(
                "age >= 0",
                name="positive_age",
            ),
            Index(None, "age"),
        )

    try:
        yield Parent.__table__, Child.__table__
    finally:
        Base.metadata.remove(Child.__table__)  # type: ignore
        Base.metadata.remove(Parent.__table__)  # type: ignore
        Base.registry.dispose()


def test_base_inherits_declarative_base():
    assert issubclass(Base, DeclarativeBase)


def test_base_has_metadata():
    assert isinstance(Base.metadata, MetaData)


def test_naming_convention_is_configured():
    assert Base.metadata.naming_convention == NAMING_CONVENTION


def test_naming_convention_keys():
    assert set(NAMING_CONVENTION) == {
        "ix",
        "uq",
        "ck",
        "fk",
        "pk",
    }


def test_primary_key_naming(model_tables):  # type: ignore
    parent, _ = model_tables  # type: ignore

    assert parent.primary_key.name == "pk_test_base_parents"  # type: ignore


def test_foreign_key_naming(model_tables):  # type: ignore
    _, child = model_tables  # type: ignore

    constraint = next(iter(child.foreign_key_constraints))  # type: ignore

    assert constraint.name == (  # type: ignore
        "fk_test_base_children_parent_id_test_base_parents"
    )


def test_unique_constraint_naming(model_tables):  # type: ignore
    _, child = model_tables  # type: ignore

    constraint = next(
        constraint
        for constraint in child.constraints  # type: ignore
        if isinstance(constraint, UniqueConstraint)
    )

    assert constraint.name == "uq_test_base_children_email"  # type: ignore


def test_check_constraint_naming(model_tables):  # type: ignore
    _, child = model_tables  # type: ignore

    constraint = next(
        constraint
        for constraint in child.constraints  # type: ignore
        if isinstance(constraint, CheckConstraint)
    )

    assert constraint.name == "ck_test_base_children_positive_age"  # type: ignore


def test_index_naming(model_tables):  # type: ignore
    _, child = model_tables  # type: ignore

    index = next(iter(child.indexes))  # type: ignore

    assert index.name == "ix_test_base_children_age"  # type: ignore


def test_models_share_metadata(model_tables):  # type: ignore
    parent, child = model_tables  # type: ignore

    assert parent.metadata is Base.metadata  # type: ignore
    assert child.metadata is Base.metadata  # type: ignore


def test_models_register_tables_in_metadata(model_tables):  # type: ignore
    parent, child = model_tables  # type: ignore

    assert parent.name in Base.metadata.tables  # type: ignore
    assert child.name in Base.metadata.tables  # type: ignore
