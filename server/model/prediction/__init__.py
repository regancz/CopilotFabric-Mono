"""Prediction data access.

Connections are created lazily via :mod:`copilotFabric.server.api`; this
package only re-exports the getters so training scripts can fetch them at
call time.
"""
from copilotFabric.server.api import (get_config_parameters, get_engine,
                                      get_mysql_connection)

__all__ = ["get_config_parameters", "get_engine", "get_mysql_connection"]
