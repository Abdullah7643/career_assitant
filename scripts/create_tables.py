from app.db.base import Base
from app.db.session import engine
from app.models.job import Job
from app.models.resume import Resume

Base.metadata.create_all(bind=engine)

print('Tables created succesfully')
