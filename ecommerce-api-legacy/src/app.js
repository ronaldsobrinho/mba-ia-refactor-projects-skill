const express = require('express');
const config = require('./config/settings');
const logger = require('./config/logger');
const { createDatabase } = require('./database/connection');
const { createSchema } = require('./database/schema');
const { seed } = require('./database/seed');

const createUserModel = require('./models/userModel');
const createCourseModel = require('./models/courseModel');
const createEnrollmentModel = require('./models/enrollmentModel');
const createPaymentModel = require('./models/paymentModel');
const createAuditLogModel = require('./models/auditLogModel');
const createReportModel = require('./models/reportModel');

const createAuthService = require('./services/authService');
const createCheckoutService = require('./services/checkoutService');
const createReportService = require('./services/reportService');
const createUserService = require('./services/userService');

const createAuthController = require('./controllers/authController');
const createCheckoutController = require('./controllers/checkoutController');
const createReportController = require('./controllers/reportController');
const createUserController = require('./controllers/userController');

const createRequireAdmin = require('./middlewares/requireAdmin');
const { errorHandler } = require('./middlewares/errorHandler');

const createAuthRoutes = require('./views/authRoutes');
const createCheckoutRoutes = require('./views/checkoutRoutes');
const createAdminRoutes = require('./views/adminRoutes');

async function bootstrap() {
    const db = createDatabase();
    await createSchema(db);

    const userModel = createUserModel(db);
    const courseModel = createCourseModel(db);
    const enrollmentModel = createEnrollmentModel(db);
    const paymentModel = createPaymentModel(db);
    const auditLogModel = createAuditLogModel(db);
    const reportModel = createReportModel(db);

    const authService = createAuthService(config);

    await seed({ config, authService, userModel, courseModel, enrollmentModel, paymentModel });

    const checkoutService = createCheckoutService({
        db, userModel, courseModel, enrollmentModel, paymentModel, auditLogModel, authService, logger,
    });
    const reportService = createReportService({ reportModel });
    const userService = createUserService({ db, userModel, enrollmentModel, paymentModel });

    const authController = createAuthController({ userModel, authService });
    const checkoutController = createCheckoutController({ checkoutService });
    const reportController = createReportController({ reportService });
    const userController = createUserController({ userService });

    const requireAdmin = createRequireAdmin({ userModel, authService });

    const app = express();
    app.use(express.json());

    app.use(createAuthRoutes({ authController }));
    app.use(createCheckoutRoutes({ checkoutController }));
    app.use(createAdminRoutes({ reportController, userController, requireAdmin }));

    app.use(errorHandler(logger));

    app.listen(config.port, () => {
        logger.info(`Frankenstein LMS rodando na porta ${config.port}...`);
    });
}

bootstrap();
