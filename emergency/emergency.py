class Emergency:
    def __init__(self, location, severity, number_of_people_affected=0):
        self.location = location
        self.severity = severity
        self.number_of_people_affected = number_of_people_affected
        self.data = {}

    def __str__(self):
        return f"Emergency(location={self.location}, severity={self.severity}, people_affected={self.number_of_people_affected}, data={self.data})"

    def __repr__(self):
        return self.__str__()
