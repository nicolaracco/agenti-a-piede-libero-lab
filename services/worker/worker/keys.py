WAITING_QUEUE = "job:waiting"


def result_key(job_id):
    return f"job:result:{job_id}"
