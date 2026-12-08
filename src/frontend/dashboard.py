import os

import pandas as pd
import requests
import streamlit as st

from src.frontend.helpers import comparable, filtered, quality

API = os.getenv('FULTON_API_URL', 'http://127.0.0.1:8000')
st.title('Fulton County Inclusive Growth')
st.caption('Mastercard IGS | Census tract 13121008203 | 2025')
st.info('One census tract only. Results do not represent all of Fulton County.')
if st.button('Refresh data'):
    st.rerun()
try:
    response = requests.get(API + '/indicators', timeout=10)
    response.raise_for_status()
    data = pd.DataFrame(response.json())
except (requests.RequestException, ValueError):
    st.error('Cannot connect to the API. Check FULTON_API_URL.')
    st.stop()
if data.empty:
    st.warning('No indicators available.')
    st.stop()
pillar = st.selectbox('Pillar', ['All'] + sorted(data.pillar.unique()))
search = st.text_input('Search indicators')
view = filtered(data, pillar, search)
st.metric('Matching indicators', len(view))
st.subheader('Reported indicator scores')
st.bar_chart(comparable(view))
st.subheader('Data completeness (all indicators)')
st.bar_chart(quality(data).set_index('field'))
st.caption('Missing values are not replaced with zero. Scores are not '
           'averaged into a new official index.')
st.dataframe(view, hide_index=True)
st.download_button('Download filtered CSV', view.to_csv(index=False),
                   'fulton_filtered.csv', 'text/csv')
st.subheader('Ethical review')
st.caption('Review labels are separate from official source values.')
try:
    response = requests.get(API + '/reviews', timeout=10)
    response.raise_for_status()
    st.dataframe(pd.DataFrame(response.json()))
except requests.RequestException:
    st.warning('Review records are unavailable.')
