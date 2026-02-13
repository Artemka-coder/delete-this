import datetime as dt 


class Task:
    def __init__(self, id: int, title: str, description: str = ""):
        self.id = id
        self.title = title
        self.description = description
        self.status = 'pending'
        self.created_at = dt.datetime.now()

    def __str__(self):
        return f'[{self.id}] {self.title} - {self.status}'