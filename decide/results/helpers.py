from collections.abc import Iterable


def get_all_actors(connection, model_run_ids=None, data_set_id=None):
    assert not (model_run_ids and data_set_id), "Provide only one of both arguments"  # noqa: S101

    if model_run_ids:
        sql = get_all_actors_by_model_run_ids_sql(model_run_ids)
    else:
        sql = get_all_actors_by_data_set_id_sql(data_set_id)

    cursor = connection.execute(sql)

    return cursor.fetchall()


def get_all_actors_by_model_run_ids_sql(model_run_ids) -> str:
    assert isinstance(model_run_ids, Iterable), "model_run_ids should be an list of integers"  # noqa: S101

    model_run_id_param = list_to_sql_param(model_run_ids)

    return f"""SELECT a.name, a.id
    FROM actor a
             INNER JOIN dataset d on a.data_set_id = d.id
             INNER JOIN modelrun m on d.id = m.data_set_id
    WHERE m.id in ({model_run_id_param})
    GROUP BY a.name, a.id
    ORDER BY a.name"""  # noqa: S608


def get_all_actors_by_data_set_id_sql(data_set_id) -> str:
    assert isinstance(data_set_id, int), "data_set_id should be an integer "  # noqa: S101

    return f"""SELECT a.name, a.id
    FROM actor a
    WHERE a.data_set_id = {data_set_id!s}
    GROUP BY a.name, a.id"""  # noqa: S608


def list_to_sql_param(list_object) -> str:
    """In some way the database API of python does not handle IN(?) very well.
    Therefor we need to create a string of our values
    :param list_object:'
    :return:
    """
    return ",".join([f"'{x}'" for x in list_object])


def handle_data_frame(df, file_name, title) -> None:
    df.to_csv(str(file_name).format("csv"))

    plt = df.plot()  # .bar()

    lgd = plt.legend(bbox_to_anchor=(1.05, 1), loc=2, borderaxespad=0.0)
    plt.set_title(title)
    plt.set_xticks(df.index)
    plt.figure.savefig(
        str(file_name).format("png"),
        bbox_extra_artists=(lgd,),
        bbox_inches="tight",
    )
