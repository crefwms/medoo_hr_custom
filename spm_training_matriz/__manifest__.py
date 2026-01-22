{
    "name": "SPM Training Matrix",
    "version": "18.0.2.0",
    "summary": "Módulo de Matriz de Treinamento",
    "description": """
        Este módulo permite gerenciar a matriz de treinamento dos funcionários, 
        incluindo cursos, frequência e histórico de treinamento realizado.
    """,
    "website": "https://www.medoo.com.br",
    "depends": ["hr", "website_slides", "base"],
    "author": "Medoo",
    "company": "C R & F Consultoria",
    "maintainer": "Medoo",
    "category": "OEA",
    "license": "LGPL-3",
    "data": [
        "security/ir.model.access.csv",
        "report/training_reports.xml",
        "report/training_report_templates.xml",
        "views/training_course_view.xml",
        "views/training_matrix_view.xml",
        "views/training_record_view.xml",
        "views/employee_training_line_view.xml",
        "views/training_dashboard.xml",
        "views/training_menu_view.xml",
    ],
    "installable": True,
    "application": True,
}