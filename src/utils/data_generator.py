"""Faker-backed fake data for TTACart tests."""

from __future__ import annotations

from dataclasses import dataclass

from faker import Faker

fake = Faker()


@dataclass
class Credentials:
  username: str
  password: str


@dataclass
class CheckoutCustomer:
  firstName: str
  lastName: str
  postalCode: str


@dataclass
class UserProfile:
  username: str
  password: str
  first_name: str
  last_name: str
  full_name: str
  email: str
  phone: str
  postal_code: str


class DataGenerator:
  @staticmethod
  def username() -> str:
    return fake.user_name()

  @staticmethod
  def password(length: int = 12) -> str:
    return fake.password(length=length)

  @staticmethod
  def credentials() -> Credentials:
    return Credentials(username=DataGenerator.username(), password=DataGenerator.password())

  @staticmethod
  def first_name() -> str:
    return fake.first_name()

  @staticmethod
  def last_name() -> str:
    return fake.last_name()

  @staticmethod
  def email() -> str:
    return fake.email()

  @staticmethod
  def phone() -> str:
    return fake.phone_number()

  @staticmethod
  def postal_code() -> str:
    return fake.zipcode()

  @staticmethod
  def checkout_customer() -> CheckoutCustomer:
    return CheckoutCustomer(
      firstName=DataGenerator.first_name(),
      lastName=DataGenerator.last_name(),
      postalCode=DataGenerator.postal_code(),
    )

  @staticmethod
  def user_profile() -> UserProfile:
    first_name = DataGenerator.first_name()
    last_name = DataGenerator.last_name()
    return UserProfile(
      username=DataGenerator.username(),
      password=DataGenerator.password(),
      first_name=first_name,
      last_name=last_name,
      full_name=f"{first_name} {last_name}",
      email=fake.email(),
      phone=DataGenerator.phone(),
      postal_code=DataGenerator.postal_code(),
    )
