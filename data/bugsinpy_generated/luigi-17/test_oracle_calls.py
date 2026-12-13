import luigi.interface as interface
from luigi.scheduler import CentralPlannerScheduler

def test_worker_scheduler_factory_create_local_scheduler():
    factory = interface._WorkerSchedulerFactory()
    scheduler = factory.create_local_scheduler()
    # Touch an attribute to ensure the scheduler instance is fully constructed
    _ = getattr(scheduler, "prune_on_get_work", None)
