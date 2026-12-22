"""Friend Suggester: a social network stored as an undirected graph."""
import json
import os
from collections import deque

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "friends.json")


class SocialNetwork:
    def __init__(self, data_file=None):
        self.graph = {}  # username -> set of friends
        self.data_file = data_file  # None keeps data in memory only
        if data_file and os.path.exists(data_file):
            self.load()

    def load(self):
        with open(self.data_file, encoding="utf-8") as f:
            data = json.load(f)
        self.graph = {user: set(friends) for user, friends in data.items()}

    def save(self):
        if not self.data_file:
            return
        data = {user: sorted(friends) for user, friends in self.graph.items()}
        temp = self.data_file + ".tmp"
        with open(temp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        os.replace(temp, self.data_file)  # avoids a half-written file

    def _require(self, *users):
        for user in users:
            if user not in self.graph:
                raise ValueError(f"No account named '{user}'.")

    def create_account(self, user):
        if not user:
            raise ValueError("Username cannot be empty.")
        if user in self.graph:
            raise ValueError(f"'{user}' already exists.")
        self.graph[user] = set()
        self.save()

    def add_friend(self, a, b):
        self._require(a, b)
        if a == b:
            raise ValueError("You cannot befriend yourself.")
        self.graph[a].add(b)
        self.graph[b].add(a)
        self.save()

    def remove_friend(self, a, b):
        self._require(a, b)
        if b not in self.graph[a]:
            raise ValueError(f"'{a}' and '{b}' are not friends.")
        self.graph[a].remove(b)
        self.graph[b].remove(a)
        self.save()

    def friends_of_friends(self, user):
        """Return (name, mutual_count) pairs, most mutual friends first."""
        self._require(user)
        mutual = {}
        for friend in self.graph[user]:
            for other in self.graph[friend]:
                if other != user and other not in self.graph[user]:
                    mutual[other] = mutual.get(other, 0) + 1
        return sorted(mutual.items(), key=lambda item: (-item[1], item[0]))

    def shortest_chain(self, start, goal):
        """BFS. Return the list of names from start to goal, or None."""
        self._require(start, goal)
        previous = {start: None}
        queue = deque([start])
        while queue:
            current = queue.popleft()
            if current == goal:
                path = []
                while current is not None:
                    path.append(current)
                    current = previous[current]
                return path[::-1]
            for friend in sorted(self.graph[current]):
                if friend not in previous:
                    previous[friend] = current
                    queue.append(friend)
        return None

    def clusters(self):
        """Iterative DFS. Return the connected components."""
        visited, groups = set(), []
        for user in sorted(self.graph):
            if user in visited:
                continue
            visited.add(user)
            stack, group = [user], []
            while stack:
                current = stack.pop()
                group.append(current)
                for friend in self.graph[current]:
                    if friend not in visited:
                        visited.add(friend)
                        stack.append(friend)
            groups.append(sorted(group))
        return groups

    def visualize(self, path=None, filename=None):
        """Draw the network, one color per cluster; a path is shown in red."""
        if not self.graph:
            raise ValueError("No accounts yet.")
        try:
            import matplotlib.pyplot as plt
            import networkx as nx
        except ImportError:
            raise ValueError("Install first: pip install networkx matplotlib")

        g = nx.Graph()
        g.add_nodes_from(sorted(self.graph))
        g.add_edges_from((a, b) for a in self.graph for b in self.graph[a])
        group_of = {u: i for i, grp in enumerate(self.clusters()) for u in grp}
        colors = [plt.cm.Set3(group_of[u] % 12) for u in g.nodes]
        pos = nx.spring_layout(g, seed=42)

        plt.figure(figsize=(8, 6))
        nx.draw(g, pos, with_labels=True, node_color=colors,
                node_size=1400, edge_color="gray")
        if path and len(path) > 1:
            nx.draw_networkx_edges(g, pos, edgelist=list(zip(path, path[1:])),
                                   edge_color="red", width=3)
        plt.title("Friend Network")
        if filename:
            plt.savefig(filename)
        else:
            plt.show()
        plt.close()


MENU = """
1. Create account
2. Add friend
3. Remove friend
4. Friends of friends
5. Shortest chain (BFS)
6. Find clusters (DFS)
7. Visualize network
0. Exit"""


def ask(prompt):
    return input(prompt).strip().lower()


def main():
    try:
        net = SocialNetwork(DATA_FILE)
    except (OSError, ValueError, AttributeError, TypeError) as error:
        print(f"Could not read {DATA_FILE}: {error}")
        return
    while True:
        print(MENU)
        try:
            choice = input("Choose: ").strip()
            if choice == "0":
                break
            elif choice == "1":
                net.create_account(ask("Username: "))
                print("Account created.")
            elif choice == "2":
                net.add_friend(ask("First user: "), ask("Second user: "))
                print("Friend added.")
            elif choice == "3":
                net.remove_friend(ask("First user: "), ask("Second user: "))
                print("Friend removed.")
            elif choice == "4":
                results = net.friends_of_friends(ask("Username: "))
                for name, count in results:
                    print(f"{name} (mutual friends: {count})")
                if not results:
                    print("No suggestions yet.")
            elif choice == "5":
                path = net.shortest_chain(ask("From: "), ask("To: "))
                print(" -> ".join(path) if path else "No connection.")
            elif choice == "6":
                groups = net.clusters()
                for i, group in enumerate(groups, 1):
                    print(f"Cluster {i}: {', '.join(group)}")
                if not groups:
                    print("No accounts yet.")
            elif choice == "7":
                start = ask("Highlight a chain from (Enter to skip): ")
                path = None
                if start:
                    path = net.shortest_chain(start, ask("To: "))
                    if not path:
                        print("No connection to highlight.")
                net.visualize(path)
            else:
                print("Invalid choice.")
        except ValueError as error:
            print("Error:", error)
        except OSError as error:
            print("Could not save data:", error)
        except (EOFError, KeyboardInterrupt):
            break


if __name__ == "__main__":
    main()
