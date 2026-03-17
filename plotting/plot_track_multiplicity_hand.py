
import uproot

root_file = '/Users/cameronpeckham/Documents/Research/mucoll/jobs/job_0_WW/reco_output_0.edm4hep.root'

def load_track_multiplicity(root_file, tree="events", tracks_collection="AllTracks"):
    """
    Return a numpy array of tracks per event.
    """
    with uproot.open(root_file) as f:
        # for each event, find length of AllTracks.type, put that as an entry into numpy array
        tree = f[tree] # navigating nested python mappings (same structure as dictionary)
        collection = tree[tracks_collection]
        field = collection["AllTracks.type"]
        arr = field.array(library="ak")
        
    print(arr)

load_track_multiplicity(root_file)

# dict1 = {'one': 1, 'two': 2}
# dict2 = {'three': 3, 'four': 4}
# dict3 = {'a': dict1, 'b': dict2}
# keys = dict3.keys()
# list = list(keys)
# print(list)