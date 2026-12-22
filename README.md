# people-you-may-know

A beginner graph project: a small social network in the terminal. Users are nodes and friendships are undirected edges.

## Features
1. Create an account
2. Add or remove a friend
3. Suggest friends of friends, ranked by mutual friends
4. Find the shortest chain between two people (BFS)
5. Find separate clusters of people (DFS)
6. Draw the network, with one color per cluster and an optional chain in red
7. Save accounts and friendships to `friends.json`

## Requirements
Python 3.6 or newer. The visualizer (menu option 7) also needs:

    pip install networkx matplotlib

The other features work without them.

## Run
    python main.py

## Example
Create `nazmul`, `jahan`, `nusrat`, `tanvir` and `sadia`. Add the friendships nazmul-jahan, nazmul-nusrat, jahan-tanvir and nusrat-tanvir.

- Friends of friends for nazmul: `tanvir (mutual friends: 2)`
- Shortest chain from nazmul to tanvir: `nazmul -> jahan -> tanvir`
- Clusters: `nazmul, jahan, nusrat, tanvir` and `sadia`

## Notes
Usernames are not case-sensitive. Data is saved to `friends.json`, in the same folder as `main.py`, after every change and is loaded at the next start. Delete that file to start fresh.
