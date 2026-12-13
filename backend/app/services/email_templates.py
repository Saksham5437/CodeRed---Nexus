from html import escape


def render_verification_email_html(
    *,
    full_name: str,
    verify_link: str,
    expire_hours: int,
    brand_name: str = "CodeRed",
) -> str:
    """Render an HTML email following the CodeRed dark editorial design system."""
    safe_name = escape(full_name)
    safe_link = escape(verify_link, quote=True)
    safe_brand = escape(brand_name)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Verify your CodeRed account</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600&family=Syne:wght@700;800&display=swap" rel="stylesheet" />
</head>
<body style="margin:0;padding:0;background-color:#0A0C0E;color:#EDE7DC;font-family:'Sora',-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
  <table role="presentation" cellpadding="0" cellspacing="0" width="100%" style="background-color:#0A0C0E;padding:40px 16px;">
    <tr>
      <td align="center">
        <table role="presentation" cellpadding="0" cellspacing="0" width="100%" style="max-width:580px;background-color:#101317;border:1px solid rgba(237,231,220,0.14);">
          <tr>
            <td style="padding:24px 32px;border-bottom:1px solid rgba(237,231,220,0.12);">
              <table role="presentation" cellpadding="0" cellspacing="0" width="100%">
                <tr>
                  <td style="font-family:'Syne','Sora',sans-serif;font-size:18px;font-weight:800;letter-spacing:0.06em;color:#EDE7DC;">
                    <span style="display:inline-block;width:8px;height:8px;border-radius:999px;background-color:#E8913C;margin-right:10px;vertical-align:middle;"></span>{safe_brand.upper()}.
                  </td>
                  <td align="right" style="font-size:10px;letter-spacing:0.16em;text-transform:uppercase;color:#2E6B72;font-weight:600;">
                    ACCOUNT VERIFICATION
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <tr>
            <td style="padding:36px 32px;">
              <p style="margin:0 0 12px 0;font-size:11px;letter-spacing:0.16em;text-transform:uppercase;color:#E8913C;font-weight:600;">
                WORKSPACE PROVISIONING
              </p>
              <h1 style="margin:0 0 16px 0;font-family:'Syne','Sora',sans-serif;font-size:28px;line-height:1.15;font-weight:700;color:#EDE7DC;">
                Welcome aboard.
              </h1>
              <p style="margin:0 0 14px 0;font-size:14px;line-height:1.65;color:#9EA5A8;">
                Hello {safe_name},
              </p>
              <p style="margin:0 0 28px 0;font-size:14px;line-height:1.65;color:#EDE7DC;">
                Your account has been created successfully. Verify your email address to activate your account and access your workspace.
              </p>

              <table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 28px 0;">
                <tr>
                  <td style="background-color:#0A0C0E;border:1px solid #E8913C;">
                    <a href="{safe_link}" target="_blank" rel="noopener noreferrer" style="display:inline-block;padding:14px 26px;font-family:'Sora',sans-serif;font-size:12px;font-weight:600;letter-spacing:0.14em;text-transform:uppercase;color:#E8913C;text-decoration:none;">
                      VERIFY EMAIL ADDRESS
                    </a>
                  </td>
                </tr>
              </table>

              <table role="presentation" cellpadding="0" cellspacing="0" width="100%" style="border-top:1px solid rgba(237,231,220,0.12);padding-top:20px;">
                <tr>
                  <td style="font-size:12px;line-height:1.6;color:#9EA5A8;">
                    <span style="color:#2E6B72;font-weight:600;">EXPIRATION NOTICE:</span>
                    This verification link expires in <strong style="color:#EDE7DC;">{expire_hours} hours</strong> and can only be used once.
                  </td>
                </tr>
                <tr>
                  <td style="padding-top:14px;font-size:11px;line-height:1.5;color:#6C7378;word-break:break-all;">
                    If the button does not open, copy and paste this URL into your browser:<br />
                    <a href="{safe_link}" style="color:#9EA5A8;text-decoration:underline;">{safe_link}</a>
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <tr>
            <td style="padding:18px 32px;background-color:#0A0C0E;border-top:1px solid rgba(237,231,220,0.12);font-size:11px;color:#6C7378;">
              Intelligent Knowledge Graph Visualization &middot; Unisys PS-01 &middot; If you did not create this account, you may ignore this email.
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""


def render_password_reset_email_html(
    *,
    full_name: str,
    reset_link: str,
    expire_minutes: int,
    brand_name: str = "CodeRed",
) -> str:
    """Render an HTML password reset email following the CodeRed dark editorial design system."""
    safe_name = escape(full_name)
    safe_link = escape(reset_link, quote=True)
    safe_brand = escape(brand_name)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Reset your CodeRed password</title>
</head>
<body style="margin:0;padding:0;background-color:#0A0C0E;color:#EDE7DC;font-family:'Sora',-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
  <table role="presentation" cellpadding="0" cellspacing="0" width="100%" style="background-color:#0A0C0E;padding:40px 16px;">
    <tr>
      <td align="center">
        <table role="presentation" cellpadding="0" cellspacing="0" width="100%" style="max-width:580px;background-color:#101317;border:1px solid rgba(237,231,220,0.14);">
          <tr>
            <td style="padding:24px 32px;border-bottom:1px solid rgba(237,231,220,0.12);">
              <span style="display:inline-block;width:8px;height:8px;border-radius:999px;background-color:#E8913C;margin-right:10px;vertical-align:middle;"></span>
              <span style="font-family:'Syne','Sora',sans-serif;font-size:18px;font-weight:800;letter-spacing:0.06em;color:#EDE7DC;">{safe_brand.upper()}.</span>
            </td>
          </tr>
          <tr>
            <td style="padding:36px 32px;">
              <p style="margin:0 0 12px 0;font-size:11px;letter-spacing:0.16em;text-transform:uppercase;color:#2E6B72;font-weight:600;">
                ACCOUNT RECOVERY
              </p>
              <h1 style="margin:0 0 16px 0;font-family:'Syne','Sora',sans-serif;font-size:26px;line-height:1.15;font-weight:700;color:#EDE7DC;">
                Reset your password.
              </h1>
              <p style="margin:0 0 24px 0;font-size:14px;line-height:1.65;color:#9EA5A8;">
                Hello {safe_name}, a password reset was requested for your account. Select the action below to choose a new password.
              </p>
              <table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 28px 0;">
                <tr>
                  <td style="background-color:#0A0C0E;border:1px solid #E8913C;">
                    <a href="{safe_link}" target="_blank" rel="noopener noreferrer" style="display:inline-block;padding:14px 26px;font-family:'Sora',sans-serif;font-size:12px;font-weight:600;letter-spacing:0.14em;text-transform:uppercase;color:#E8913C;text-decoration:none;">
                      RESET PASSWORD
                    </a>
                  </td>
                </tr>
              </table>
              <p style="margin:0;font-size:12px;line-height:1.6;color:#9EA5A8;">
                This link expires in <strong style="color:#EDE7DC;">{expire_minutes} minutes</strong>. If you did not request a reset, ignore this email.
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""
