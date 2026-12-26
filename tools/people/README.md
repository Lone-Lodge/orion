# people

Makes `orbs/mimic/people.moves`, the movements of real people that `people_habits()` in
[`mimic`](../../orbs/mimic) teaches, out of recordings from Carnegie Mellon University.

1. Get the recordings named in `pack.or` as `.bvh`, in one folder. They are Bruce Hahne's version of
   the collection, and lie among other places at
   `https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/137/137_28.bvh`.
2. `dist/orbit.exe run tools/people/pack.or -- <the folder>` writes `people.moves` where you stand.
3. Move it to `orbs/mimic/`, and run `bash tools/gates.sh orb_`.

`pack.or` says which recordings are taken and which part of each. Look at one before it is let in: many in
the collection stoop, look down or hold their arms out. It also mends what is the same in all recordings of one
person: the markers sat in front of the joints, so hips and knees are moved back.

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with
funding from NSF EIA-0196217. It is free for all use.
