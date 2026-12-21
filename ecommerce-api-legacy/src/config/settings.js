const config = Object.freeze({
    port: Number(process.env.PORT) || 3000,
    dbUser: process.env.DB_USER || '',
    dbPass: process.env.DB_PASS || '',
    paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
    smtpUser: process.env.SMTP_USER || '',
});

module.exports = config;
