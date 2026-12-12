from neo4j import GraphDatabase # the Neo4j connector

driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j","velotron123")) # connect

with driver.session() as s:    # open a session
    # Question 1 : how big is the map ? 
    print("Cards    :", s.run("MATCH (c:Clause) RETURN count(c) AS n").single()["n"])   # count all cards
    print("Pointers :", s.run("MATCH ()-[r:REFERS_TO]->() RETURN count(r) AS n").single()["n"]) #count pointer arrows
    print("Placeholders:", s.run("MATCH (c:Clause {placeholder: true}) RETURN count(c) AS n").single()["n"])    # count empty cards

    # Question 2: which card has the most pointers given out ?
    top = s.run("MATCH (a:Clause)-[r:REFERS_TO]->() "       # every card with outgoing pointers
                "RETURN a.id AS id, a.title as title, count(r) AS n "
                "ORDER BY n DESC LIMIT 1").single()     # keep the biggest one  
    print("\nMost pointers:", top["id"], "-", top["title"], f"({top['n']} pointers)")

    # Question 3: what does that card point to ?
    for row in s.run("MATCH (a:Clause {id:$id})-[:REFERS_TO]->(b:Clause) "  # follow its arrows
                     "RETURN b.id AS id, b.title AS title, b.placeholder AS ph LIMIT 8",
                     id=top["id"]):
        print(" ->", row["id"], "|", row["title"] or "(book not loaded)")       # placeholders have no title

driver.close()