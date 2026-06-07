from plotting.readers.cluster import iter_cluster_kinematics
from plotting.readers.mcparticle import iter_mcparticle_kinematics
from plotting.readers.pfo import iter_pfo_kinematics
from plotting.readers.track import iter_track_kinematics


KINEMATIC_READERS = {
    "MC particle": iter_mcparticle_kinematics,
    "Track": iter_track_kinematics,
    "Cluster": iter_cluster_kinematics,
    "PFO": iter_pfo_kinematics,
}