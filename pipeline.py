import extract
import transform   
import load
import queries

def run():
    print("Step (1/4): extract")
    extract.run()
    print("Step (2/4): transform")
    transform.run()
    print("Step (3/4): load")
    load.run()
    print("Step (4/4): queries")
    queries.run()

if __name__ == "__main__":
    run()