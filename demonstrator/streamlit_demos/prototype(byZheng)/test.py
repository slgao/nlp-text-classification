import streamlit as st
import anotation as ano
#########################
st.title('NEP Text Classification Demo')
txt = st.text_area('Text to analyze', height=250)
container = st.beta_container()
all = st.checkbox("Select all")
if all:
    selected_options = container.multiselect("Select one or more topics you want to show:",
                                           ['Human', 'Ecology'],['Human', 'Ecology'])
else:
    selected_options =  container.multiselect("Select one or more topics you want to show:",
                                              ['Human', 'Ecology'])
if selected_options and txt:
    ano.annotation(txt,selected_options)