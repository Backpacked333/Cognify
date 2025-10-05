from setuptools import find_packages, setup

setup(
    name="eeg_learning",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.100.0",
        "uvicorn[standard]>=0.23.0",
        "sqlalchemy>=2.0.0",
        "asyncpg>=0.28.0",
        "alembic>=1.12.0",
        "redis>=4.6.0",
        "numpy>=1.24.0",
        "scipy>=1.11.0",
        "scikit-learn>=1.3.0",
        "pywavelets>=1.4.1",
        "mne>=1.5.0",
        "pydantic>=2.0.0",
        "pydantic-settings>=2.0.0",
        "python-jose[cryptography]>=3.3.0",
        "passlib[bcrypt]>=1.7.4",
        "python-multipart>=0.0.6",
    ],
    python_requires=">=3.10",
)
