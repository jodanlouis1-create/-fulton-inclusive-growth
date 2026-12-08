import pandas as pd


def filtered(data, pillar='All', search=''):
    result = data.copy()
    if pillar != 'All':
        result = result[result['pillar'] == pillar]
    if search:
        result = result[result['metric'].str.contains(
            search, case=False, regex=False, na=False)]
    return result


def quality(data):
    fields = ['tract_value', 'benchmark_value', 'score']
    return pd.DataFrame({'field': fields,
                         'missing': data[fields].isna().sum().tolist()})


def comparable(data):
    return data.dropna(subset=['score']).set_index('metric')['score']
