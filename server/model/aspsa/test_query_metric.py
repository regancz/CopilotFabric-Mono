"""Demo script: query one metric row for a performance id.

Run it as a script against a live lab environment; importing it performs
no I/O and opens no connections.
"""
from Benchmark_Deploy_Tool import initialize
from copilotFabric.server.config import load_config


def get_ssh_client():
    ssh_cfg = load_config()['SSH']
    return initialize.ssh_connect(ssh_cfg['Host'], ssh_cfg['Port'],
                                  ssh_cfg['Username'], ssh_cfg['Password'])


def query_metric(performance_id='a7e084a5-b42d-11ee-9035-005056c00008-0',
                 metric_name='throughput'):
    db_cfg = load_config()['Database']['Mysql']
    connection = initialize.mysql_connect(db_cfg['Host'], db_cfg['Port'], db_cfg['User'],
                                          db_cfg['Password'], db_cfg['Database'])
    try:
        with connection.cursor() as cursor:
            connection.ping(reconnect=True)
            query = f"SELECT {metric_name} FROM performance_metric WHERE id = %s"
            cursor.execute(query, (performance_id,))
            col_rows = cursor.fetchall()
            metric_val = []
            for d in col_rows:
                for val in d.items():
                    metric_val.append(val[1])
            connection.commit()
    finally:
        print("query_metric done")
    return metric_val


if __name__ == '__main__':
    print(query_metric())
