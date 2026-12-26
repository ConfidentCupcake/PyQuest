def overdue(db, today):
    question = """
        SELECT person, COUNT(*) FROM loans
        WHERE due < ? AND back = 0
        GROUP BY person
        ORDER BY COUNT(*) DESC, person
    """
    return db.execute(question, (today,)).fetchall()
