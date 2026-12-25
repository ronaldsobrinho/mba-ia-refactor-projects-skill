const { AppError } = require('../middlewares/errorHandler');
const { ROLES, PAYMENT_STATUS } = require('../models/constants');

const APPROVED_CARD_PREFIX = '4';

module.exports = function createCheckoutService({
    db, userModel, courseModel, enrollmentModel, paymentModel, auditLogModel, authService, logger,
}) {
    return {
        async checkout({ userName, email, password, courseId, cardNumber }) {
            const course = await courseModel.findActiveById(courseId);
            if (!course) throw new AppError('Curso não encontrado', 404);

            const { enrollmentId, userId } = await db.transaction(async (tx) => {
                let user = await userModel.findByEmail(email, tx);
                if (user && !authService.verifyPassword(password, user.pass)) {
                    throw new AppError('Senha inválida', 401);
                }
                if (!user && !password) throw new AppError('Senha obrigatória', 400);

                logger.info(`Processando pagamento do cartão final ${cardNumber.slice(-4)}`);
                const status = cardNumber.startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
                if (status === PAYMENT_STATUS.DENIED) throw new AppError('Pagamento recusado', 400);

                if (!user) {
                    const passwordHash = authService.hashPassword(password);
                    user = await userModel.create({ name: userName, email, passwordHash, role: ROLES.USER }, tx);
                }

                const enrollment = await enrollmentModel.create(user.id, courseId, tx);
                await paymentModel.create(enrollment.id, course.price, status, tx);
                await auditLogModel.create(`Checkout curso ${courseId} por ${user.id}`, tx);
                return { enrollmentId: enrollment.id, userId: user.id };
            });

            logger.info(`Checkout concluído para usuario_id=${userId}, curso=${course.title}`);
            return { enrollmentId };
        },
    };
};
