import luigi

def test_task_to_str_params():
    class MyTask(luigi.Task):
        a = luigi.Parameter()
        b = luigi.Parameter(significant=False)

    # Instantiate the task with both a significant and a non‑significant parameter
    task = MyTask(a='value1', b='value2')
    # Invoke the method that was changed in the commit. The call will exercise
    # the branch where the parameter is significant (a) and the branch where it
    # is not (b).
    result = task.to_str_params()
    # Access the result to ensure the call is not optimized away.
    _ = result
