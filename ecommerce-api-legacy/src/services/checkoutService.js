const { AppError } = require('../middlewares/errorHandler');

const APPROVED_CARD_PREFIX = '4';

module.exports = function createCheckoutService({
    db, userModel, courseModel, enrollmentModel, paymentModel, auditLogModel, authService, logger,
}) {
    return {
        async checkout({ userName, email, password, courseId, cardNumber }) {
            const course = await courseModel.findActiveById(courseId);
            if (!course) throw new AppError('Curso não encontrado', 404);

            const existingUser = await userModel.findByEmail(email);
            let userId;

            if (existingUser) {
                if (!authService.verifyPassword(password, existingUser.pass)) {
                    throw new AppError('Senha inválida', 401);
                }
                userId = existingUser.id;
            } else {
                if (!password) throw new AppError('Senha obrigatória', 400);
                const passwordHash = authService.hashPassword(password);
                const created = await userModel.create({ name: userName, email, passwordHash, role: 'user' });
                userId = created.id;
            }

            logger.info(`Processando pagamento do cartão final ${cardNumber.slice(-4)}`);
            const status = cardNumber.startsWith(APPROVED_CARD_PREFIX) ? 'PAID' : 'DENIED';
            if (status === 'DENIED') throw new AppError('Pagamento recusado', 400);

            const enrollment = await db.transaction(async (tx) => {
                const created = await enrollmentModel.create(userId, courseId, tx);
                await paymentModel.create(created.id, course.price, status, tx);
                await auditLogModel.create(`Checkout curso ${courseId} por ${userId}`, tx);
                return created;
            });

            logger.info(`Checkout concluído para usuario_id=${userId}, curso=${course.title}`);
            return { enrollmentId: enrollment.id };
        },
    };
};
