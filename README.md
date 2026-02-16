# Steam Games Analytics POC

This work in progress is a demonstration project showcasing an **end-to-end data pipeline workflow** using real-world data from the Steam API.

Built to illustrate modern analytics engineering practices, this POC mirrors production-level workflows while remaining lightweight and portable.

<br>

## 💡 Project Overview



**Objective:** Showcase the ability to extract, transform, model, and visualize data using modern data engineering tools while demonstrating cloud-ready workflows.



### **Pipeline:**

Steam API → Polars DataFrames → DuckDB (raw tables) → dbt (staging & fact models) → Streamlit dashboard

This structure mirrors a typical **cloud-native analytics workflow**:



- Raw data ingestion  

- Structured warehouse-like storage  

- Transformation & modeling with dbt  

- Interactive visualization and insights with Streamlit  

<br>

## 🛠️ Tools & Skills Highlighted



| Layer                  | Tool / Framework     | Skills Demonstrated |
|------------------------|-------------------|-------------------|
| Data Extraction        | Python + Polars     | API integration, JSON parsing, ETL logic |
| Data Warehouse         | DuckDB             | SQL, schema design, raw vs. staging tables, Redshift-compatible workflow |
| Transformations        | dbt                | Staging models, fact/dimension tables, modular transformations, analytics engineering best practices |
| Visualization          | Streamlit          | Cloud-ready dashboards, data storytelling, Python visualization |
| Workflow & Repo Design | Git, modular structure | Clean repo organization, reproducible pipelines, version control |


