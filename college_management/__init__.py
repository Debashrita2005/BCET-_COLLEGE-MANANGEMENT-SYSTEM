import pymysql

# Install PyMySQL as MySQLdb for Django MySQL backend
pymysql.install_as_MySQLdb()

# Ensure compatibility with standard local MySQL / XAMPP MariaDB servers
from django.db.backends.base.base import BaseDatabaseWrapper
BaseDatabaseWrapper.check_database_version_supported = lambda self: None

from django.db.backends.mysql.features import DatabaseFeatures
DatabaseFeatures.can_return_columns_from_insert = property(
    lambda self: bool(self.connection.mysql_is_mariadb and getattr(self.connection, 'mysql_version', (0,)) >= (10, 5))
)
