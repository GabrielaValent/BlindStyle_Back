from setuptools import setup, find_packages

setup(
    name="blindstyle",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.68.0",
        "uvicorn>=0.15.0",
        "python-dotenv>=0.19.0",
        "sqlalchemy>=1.4.23",
        "pydantic>=1.8.2",
        "python-jose[cryptography]>=3.3.0",
        "passlib[bcrypt]>=1.7.4",
        "python-multipart>=0.0.5",
        "dependency-injector>=4.41.0",
        "alembic>=1.7.4"
    ],
)