"""
Project package for the Cavin Otieno Medical Clinic website.

The MySQL compatibility shim is only registered when PyMySQL is available.
Cloud deployments run on PostgreSQL and do not install the MySQL driver, so
the import has to stay optional.
"""

try:  # PyMySQL exposes itself as MySQLdb for local XAMPP and MariaDB setups.
    import pymysql
except ImportError:  # PostgreSQL deployments do not need the MySQL driver.
    pass
else:
    pymysql.install_as_MySQLdb()
