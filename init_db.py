# -*- coding: utf-8 -*-
from sqlalchemy import inspect

from core.database import engine, DATABASE_PATH

# Importação explícita da classe Base
from models.base import Base
from models import finance

# Importar os modelos para registrá-los no metadata
from models.customer import Customer
from models.device import Device
from models.service_order import (
    ServiceOrder,
    ServiceOrderStatusHistory,
)
from models.service_order_details import (
    ServiceOrderDiagnosis,
    ServiceProcedure,
    ServiceTest,
)

def initialize_database():

    print("=" * 55)
    print("KAMIGUCHI TECH MANAGER")
    print("Inicialização do banco de dados")
    print("=" * 55)

    try:

        Base.metadata.create_all(bind=engine)

        inspector = inspect(engine)
        tables = inspector.get_table_names()

        print("\nBanco inicializado com sucesso!")
        print(f"\nLocalização:\n{DATABASE_PATH}")

        print("\nTabelas criadas:")

        for table in tables:
            print(f" - {table}")

        print("\nEstrutura inicial concluída.")

    except Exception as error:

        print("\nErro ao inicializar o banco:")
        print(error)

        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    initialize_database()
