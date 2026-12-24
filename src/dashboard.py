"""Streamlit dashboard to browse employees and check-ins."""
import base64
import datetime

import mysql.connector
import pandas as pd
import streamlit as st

import config

EMPLOYEES = "Employés"
ALL_CHECK_INS = "Tous les pointages"
BY_EMPLOYEE = "Par employé"
BY_DATE = "Par date"


def query(sql, params=()):
    connection = mysql.connector.connect(**config.DB_CONFIG)
    try:
        cursor = connection.cursor()
        cursor.execute(sql, params)
        return pd.DataFrame(cursor.fetchall(), columns=cursor.column_names)
    finally:
        connection.close()


def format_time(value):
    if pd.isna(value):
        return ""
    return (datetime.datetime.min + value).strftime("%H:%M:%S")


def show_check_ins(df):
    if df.empty:
        st.info("Aucun pointage.")
        return
    df["heure"] = df["heure"].apply(format_time)
    st.dataframe(df, hide_index=True)


st.set_page_config(page_title="Pointage", page_icon=":office:", layout="wide")
page = st.sidebar.radio("Navigation", [EMPLOYEES, ALL_CHECK_INS, BY_EMPLOYEE, BY_DATE])
st.title(page)

if page == EMPLOYEES:
    df = query("SELECT id, nom, prenom, image FROM personnel")
    df["image"] = df["image"].apply(
        lambda data: f"data:image/jpeg;base64,{base64.b64encode(data).decode()}" if data else None
    )
    st.dataframe(df, hide_index=True,
                 column_config={"image": st.column_config.ImageColumn("photo")})

elif page == ALL_CHECK_INS:
    show_check_ins(query("SELECT id, date, heure FROM pointage"))

elif page == BY_EMPLOYEE:
    employees = query("SELECT id, nom, prenom FROM personnel")
    names = {row.id: f"{row.prenom} {row.nom}" for row in employees.itertuples()}
    selected = st.sidebar.selectbox("Employé", list(names), format_func=names.get)
    if selected is not None:
        show_check_ins(query("SELECT id, date, heure FROM pointage WHERE id = %s", (int(selected),)))

elif page == BY_DATE:
    selected_date = st.sidebar.date_input("Date")
    show_check_ins(query(
        """SELECT p.id, pe.nom, pe.prenom, p.date, p.heure
           FROM pointage p JOIN personnel pe ON p.id = pe.id
           WHERE p.date = %s""",
        (selected_date,),
    ))
