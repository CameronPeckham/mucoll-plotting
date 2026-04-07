import numpy as np


class MultiplicityObservable:
    name = "multiplicity"
    xlabel_template = "{label} per event"

    def compute(self, selector, root_file):
        return selector.load_counts(root_file)

    def xlabel(self, selector):
        return self.xlabel_template.format(label=selector.object_label)

    def default_bins(self, values):
        max_count = int(np.max(values)) if len(values) else 0
        return np.arange(0, max_count + 2, 1)