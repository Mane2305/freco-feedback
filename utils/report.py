import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_USER", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASS", "")

def generate_summary_report(df):
    """Generate a comprehensive summary report from analyzed feedback"""
    try:
        # Basic statistics
        total_reviews = len(df)
        avg_rating = df["rating"].mean()
        avg_sentiment = df["sentiment_score"].mean()
        
        # Top rated items
        top_items = (
            df.groupby("item")["rating"]
            .agg(['mean', 'count'])
            .sort_values('mean', ascending=False)
            .head(5)
            .reset_index()
        )
        
        # Bottom rated items
        bottom_items = (
            df.groupby("item")["rating"]
            .agg(['mean', 'count'])
            .sort_values('mean', ascending=True)
            .head(3)
            .reset_index()
        )
        
        # Category performance
        category_performance = (
            df.groupby("category")["rating"]
            .mean()
            .sort_values(ascending=False)
        )
        
        # Sentiment breakdown
        positive_reviews = len(df[df['sentiment_score'] > 0.1])
        neutral_reviews = len(df[abs(df['sentiment_score']) <= 0.1])
        negative_reviews = len(df[df['sentiment_score'] < -0.1])
        
        # Recommendation rate
        if 'would_recommend' in df.columns:
            recommend_yes = (df['would_recommend'] == 'Yes').sum()
            recommend_rate = (recommend_yes / total_reviews * 100) if total_reviews > 0 else 0
        else:
            recommend_rate = 0
        
        # Generate report
        report = f"""
╔══════════════════════════════════════════════════════════════╗
║           🌟 FRECO CAFÉ FEEDBACK SUMMARY REPORT 🌟          ║
╚══════════════════════════════════════════════════════════════╝

📅 Report Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}

═══════════════════════════════════════════════════════════════

📊 OVERVIEW
───────────────────────────────────────────────────────────────
• Total Reviews: {total_reviews}
• Average Rating: {avg_rating:.2f} / 5.0 ⭐
• Average Sentiment Score: {avg_sentiment:.3f}
• Customer Recommendation Rate: {recommend_rate:.1f}%

═══════════════════════════════════════════════════════════════

😊 SENTIMENT BREAKDOWN
───────────────────────────────────────────────────────────────
• Positive Reviews: {positive_reviews} ({positive_reviews/total_reviews*100:.1f}%)
• Neutral Reviews: {neutral_reviews} ({neutral_reviews/total_reviews*100:.1f}%)
• Negative Reviews: {negative_reviews} ({negative_reviews/total_reviews*100:.1f}%)

═══════════════════════════════════════════════════════════════

🏆 TOP 5 PERFORMING ITEMS
───────────────────────────────────────────────────────────────
"""
        
        for idx, row in top_items.iterrows():
            report += f"{idx+1}. {row['item']:<40} {row['mean']:.2f} ⭐ ({int(row['count'])} reviews)\n"
        
        report += f"""
═══════════════════════════════════════════════════════════════

⚠️  ITEMS NEEDING ATTENTION
───────────────────────────────────────────────────────────────
"""
        
        for idx, row in bottom_items.iterrows():
            report += f"{idx+1}. {row['item']:<40} {row['mean']:.2f} ⭐ ({int(row['count'])} reviews)\n"
        
        report += f"""
═══════════════════════════════════════════════════════════════

📈 CATEGORY PERFORMANCE
───────────────────────────────────────────────────────────────
"""
        
        for category, rating in category_performance.items():
            bar_length = int(rating * 4)
            bar = '█' * bar_length + '░' * (20 - bar_length)
            report += f"{category:<20} {bar} {rating:.2f} ⭐\n"
        
        report += f"""
═══════════════════════════════════════════════════════════════

💡 RECOMMENDATIONS
───────────────────────────────────────────────────────────────
"""
        
        # Add intelligent recommendations
        if avg_rating >= 4.5:
            report += "✓ Excellent performance! Maintain current quality standards.\n"
            report += "✓ Consider expanding popular menu items.\n"
        elif avg_rating >= 4.0:
            report += "✓ Good performance overall. Focus on consistency.\n"
            report += "✓ Address feedback on lower-rated items.\n"
        elif avg_rating >= 3.0:
            report += "⚠ Performance needs improvement. Review processes.\n"
            report += "⚠ Investigate common complaints in negative reviews.\n"
        else:
            report += "🚨 URGENT: Immediate action required.\n"
            report += "🚨 Comprehensive review of operations needed.\n"
        
        if negative_reviews > total_reviews * 0.2:
            report += f"⚠ High negative sentiment ({negative_reviews} reviews). Prioritize customer concerns.\n"
        
        if recommend_rate < 70:
            report += f"⚠ Low recommendation rate ({recommend_rate:.1f}%). Focus on customer satisfaction.\n"
        
        report += """
═══════════════════════════════════════════════════════════════

Thank you for using Freco Café Analytics! 
For support, visit: https://github.com/yourusername/freco-cafe

═══════════════════════════════════════════════════════════════
"""
        
        return report
        
    except Exception as e:
        return f"Error generating report: {e}"

def send_email(subject, body, to_email):
    """Send email with report (requires SMTP configuration)"""
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        print("Email credentials not configured. Set EMAIL_USER and EMAIL_PASS in .env file")
        return False
    
    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = to_email
        msg["Subject"] = subject
        
        msg.attach(MIMEText(body, "plain"))
        
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)
        
        print(f"Email sent successfully to {to_email}")
        return True
        
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False

def export_to_pdf(report_content, filename="report.pdf"):
    """Export report to PDF (requires reportlab)"""
    try:
        from reportlab.lib.pagesizes import letter # type: ignore
        from reportlab.pdfgen import canvas # type: ignore
        from reportlab.lib.units import inch # type: ignore
        
        c = canvas.Canvas(filename, pagesize=letter)
        width, height = letter
        
        # Title
        c.setFont("Helvetica-Bold", 16)
        c.drawString(1*inch, height - 1*inch, "Freco Café - Feedback Report")
        
        # Content
        c.setFont("Courier", 10)
        y = height - 1.5*inch
        
        for line in report_content.split('\n'):
            if y < 1*inch:
                c.showPage()
                y = height - 1*inch
            c.drawString(0.5*inch, y, line[:100])  # Limit line length
            y -= 12
        
        c.save()
        return True
        
    except ImportError:
        print("reportlab not installed. Install with: pip install reportlab")
        return False
    except Exception as e:
        print(f"Error exporting to PDF: {e}")
        return False

def generate_csv_export(df, filename="feedback_export.csv"):
    """Export filtered data to CSV"""
    try:
        df.to_csv(filename, index=False)
        return True
    except Exception as e:
        print(f"Error exporting to CSV: {e}")
        return False