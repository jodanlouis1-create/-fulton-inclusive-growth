import pandas as pd

from src.frontend.helpers import comparable, filtered, quality


def test_dashboard_data():
    data = pd.DataFrame({'pillar': ['Place', 'Economy'],
                         'metric': ['Housing', 'Jobs'], 'score': [12, None],
                         'tract_value': [1, None], 'benchmark_value': [2, 3]})
    assert len(filtered(data)) == 2
    assert len(filtered(data, 'Place')) == 1
    assert len(filtered(data, search='jobs')) == 1
    assert filtered(data, search='[').empty
    assert quality(data)['missing'].tolist() == [1, 0, 1]
    assert comparable(data).tolist() == [12]
