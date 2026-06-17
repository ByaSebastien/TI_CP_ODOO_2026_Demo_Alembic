
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.repositories.product_repository import ProductRepository
from config import DATABASE_URL

engine = create_engine(DATABASE_URL)

Session = sessionmaker(bind=engine)

def main():
    # Create a new session
    session = Session()

    # Perform database operations here
    # For example, you can query the database or add new records
    repo = ProductRepository(session)

    print("Reading product with ID 1...")

    product = repo.read_by_id(1)

    session.close()

    print(product)
    print(product.product_type)
    print(product.stock)

    # Close the session when done
    session.close()

if __name__ == "__main__":
    main()