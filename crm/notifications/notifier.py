#!/usr/bin/env python3
"""
Notification service for HITL workflow
"""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List
import asyncio
import aiohttp

class NotificationService:
    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "localhost")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_pass = os.getenv("SMTP_PASS", "")
        self.slack_webhook = os.getenv("SLACK_WEBHOOK_URL", "")
        
    async def notify_proposal_created(self, proposal: Dict):
        """Notify when new proposal needs review"""
        subject = f"New {proposal['type']} proposal from {proposal['agent']}"
        message = f"""
        A new proposal requires your review:
        
        Agent: {proposal['agent']}
        Type: {proposal['type']}
        Risk Score: {proposal['risk_score']:.1%}
        Campaign: {proposal['campaign_id']}
        
        Review at: http://localhost:3000/dashboard/review
        """
        
        await self._send_notification(subject, message, proposal['id'])
    
    async def notify_decision_made(self, proposal_id: str, action: str, user_id: str):
        """Notify when decision is made on proposal"""
        subject = f"Proposal {action}: {proposal_id}"
        message = f"""
        Proposal {proposal_id} has been {action} by {user_id}.
        """
        
        await self._send_notification(subject, message, proposal_id)
    
    async def _send_notification(self, subject: str, message: str, proposal_id: str):
        """Send notification via email and Slack"""
        if os.getenv("DRY_RUN") == "true":
            print(f"[DRY_RUN] Notification: {subject}")
            return
            
        # Send email
        if self.smtp_user:
            await self._send_email(subject, message)
        
        # Send Slack
        if self.slack_webhook:
            await self._send_slack(subject, message)
    
    async def _send_email(self, subject: str, message: str):
        """Send email notification"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.smtp_user
            msg['To'] = os.getenv("NOTIFICATION_EMAIL", "admin@example.com")
            msg['Subject'] = subject
            
            msg.attach(MIMEText(message, 'plain'))
            
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_pass)
            server.send_message(msg)
            server.quit()
        except Exception as e:
            print(f"Email notification failed: {e}")
    
    async def _send_slack(self, subject: str, message: str):
        """Send Slack notification"""
        try:
            payload = {
                "text": subject,
                "blocks": [
                    {
                        "type": "section",
                        "text": {"type": "mrkdwn", "text": message}
                    }
                ]
            }
            
            async with aiohttp.ClientSession() as session:
                await session.post(self.slack_webhook, json=payload)
        except Exception as e:
            print(f"Slack notification failed: {e}")