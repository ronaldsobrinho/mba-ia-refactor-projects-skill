const express = require('express');
const config = require('./config/settings');
const { createAndSeedDatabase, inTransaction } = require('./database');

const { createUserModel } = require('./models/userModel');
const { createCourseModel } = require('./models/courseModel');
const { createEnrollmentModel } = require('./models/enrollmentModel');
const { createPaymentModel } = require('./models/paymentModel');
const { createAuditLogModel } = require('./models/auditLogModel');
const { createReportModel } = require('./models/reportModel');

const { createCheckoutService } = require('./services/checkoutService');
const { createReportService } = require('./services/reportService');

const { createCheckoutController } = require('./controllers/checkoutController');
const { createReportController } = require('./controllers/reportController');
const { createUserController } = require('./controllers/userController');

const { createCheckoutRoutes } = require('./views/checkoutRoutes');
const { createReportRoutes } = require('./views/reportRoutes');
const { createUserRoutes } = require('./views/userRoutes');

const { createErrorHandler } = require('./middlewares/errorHandler');

async function bootstrap() {
    const db = await createAndSeedDatabase();
    const runInTransaction = (work) => inTransaction(db, work);

    const userModel = createUserModel(db);
    const courseModel = createCourseModel(db);
    const enrollmentModel = createEnrollmentModel(db);
    const paymentModel = createPaymentModel(db);
    const auditLogModel = createAuditLogModel(db);
    const reportModel = createReportModel(db);

    const checkoutService = createCheckoutService({
        courseModel, userModel, enrollmentModel, paymentModel, auditLogModel, runInTransaction,
    });
    const reportService = createReportService({ reportModel });

    const checkoutController = createCheckoutController({ checkoutService });
    const reportController = createReportController({ reportService });
    const userController = createUserController({ userModel, enrollmentModel, paymentModel, runInTransaction });

    const app = express();
    app.use(express.json());

    app.use(createCheckoutRoutes({ checkoutController }));
    app.use(createReportRoutes({ reportController }));
    app.use(createUserRoutes({ userController }));

    app.use(createErrorHandler());

    app.listen(config.port, () => {
        console.log(`Frankenstein LMS rodando na porta ${config.port}...`);
    });
}

bootstrap().catch((err) => {
    console.error('Falha ao iniciar a aplicação', err);
    process.exit(1);
});
