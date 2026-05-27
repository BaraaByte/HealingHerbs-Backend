from flask import Blueprint, Response
from app.models.health import DailyStat
from app.utils.decorators import token_required
from app.utils.response import APIResponse
from app.utils.errors import NotFoundError

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


@reports_bp.route('/health/html', methods=['GET'])
@token_required
def get_health_html_report(current_user):
    """Render a simple HTML report for daily stats."""
    try:
        stats = DailyStat.query.filter_by(user_id=current_user.id).order_by(DailyStat.date.desc()).all()

        if not stats:
            html = """
            <html><head><title>Health Report</title></head><body>
            <h1>Health Report</h1>
            <p>لا يوجد بيانات صحية حتى الآن.</p>
            </body></html>
            """
            return Response(html, mimetype='text/html')

        rows = ''.join(
            f"<tr><td>{i + 1}</td><td>{stat.date}</td><td>{stat.sugar_level}</td><td>{stat.blood_pressure_systolic or '-'} / {stat.blood_pressure_diastolic or '-'}</td><td>{stat.notes or '-'}</td></tr>"
            for i, stat in enumerate(stats)
        )

        html = f"""
        <html>
            <head>
                <meta charset='UTF-8'>
                <title>Health Report</title>
                <style>
                    body {{ font-family: Arial, sans-serif; direction: rtl; text-align: right; }}
                    table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
                    th, td {{ border: 1px solid #ddd; padding: 10px; }}
                    th {{ background: #10b981; color: white; }}
                    tr:nth-child(even) {{ background: #f9f9f9; }}
                </style>
            </head>
            <body>
                <h1>تقرير الصحة الشخصية</h1>
                <p>عدد السجلات: {len(stats)}</p>
                <table>
                    <thead>
                        <tr>
                            <th>#</th>
                            <th>التاريخ</th>
                            <th>مستوى السكر</th>
                            <th>الضغط (انقباضي/انبساطي)</th>
                            <th>ملاحظات</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows}
                    </tbody>
                </table>
            </body>
        </html>
        """
        return Response(html, mimetype='text/html')
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)
