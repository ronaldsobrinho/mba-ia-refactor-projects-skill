const crypto = require('crypto');
const express = require('express');
const config = require('./config/settings');
const { createDatabase, createSchema } = require('./database');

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

const logger = console;

async function seed({ userModel, courseModel, enrollmentModel, paymentModel, authService }) {
    // Sem a variável de ambiente a conta recebe uma senha aleatória que ninguém conhece.
    const seedHash = (password) => authService.hashPassword(password || crypto.randomBytes(32).toString('hex'));

    const cleanArchitecture = await courseModel.create({ title: 'Clean Architecture', price: 997.0, active: 1 });
    await courseModel.create({ title: 'Docker', price: 497.0, active: 1 });

    const student = await userModel.create({
        name: 'Leonan',
        email: 'leonan@fullcycle.com.br',
        passwordHash: seedHash(config.userSeedPassword),
        role: 'user',
    });
    await userModel.create({
        name: 'Admin',
        email: 'admin@fullcycle.com.br',
        passwordHash: seedHash(config.adminSeedPassword),
        role: 'admin',
    });

    const enrollment = await enrollmentModel.create(student.id, cleanArchitecture.id);
    await paymentModel.create(enrollment.id, cleanArchitecture.price, 'PAID');
}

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

    await seed({ userModel, courseModel, enrollmentModel, paymentModel, authService });

    const checkoutService = createCheckoutService({
        db, userModel, courseModel, enrollmentModel, paymentModel, auditLogModel, authService, logger,
    });
    const reportService = createReportService({ reportModel });
    const userService = createUserService({ db, userModel, enrollmentModel, paymentModel });

    const authController = createAuthController({ userModel, authService });
    const checkoutController = createCheckoutController({ checkoutService, authService });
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
        logger.log(`Frankenstein LMS rodando na porta ${config.port}...`);
    });
}

bootstrap();
