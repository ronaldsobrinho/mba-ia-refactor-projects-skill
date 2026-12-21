const { AppError } = require('../errors/AppError');
const { APPROVED_CARD_PREFIX, DEFAULT_SIGNUP_PASSWORD, PAYMENT_STATUS } = require('../utils/constants');
const { hashPassword } = require('../utils/password');

function createCheckoutService({ courseModel, userModel, enrollmentModel, paymentModel, auditLogModel, runInTransaction }) {
    return {
        async checkout({ username, email, password, courseId, cardNumber }) {
            const course = await courseModel.findActiveById(courseId);
            if (!course) throw new AppError('Curso não encontrado', 404);

            let user = await userModel.findByEmail(email);
            if (!user) {
                const passwordHash = hashPassword(password || DEFAULT_SIGNUP_PASSWORD);
                const userId = await userModel.create({ name: username, email, passwordHash });
                user = { id: userId };
            }

            const paymentStatus = cardNumber.startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
            if (paymentStatus === PAYMENT_STATUS.DENIED) throw new AppError('Pagamento recusado', 400);

            const enrollmentId = await runInTransaction(async () => {
                const newEnrollmentId = await enrollmentModel.create({ userId: user.id, courseId });
                await paymentModel.create({ enrollmentId: newEnrollmentId, amount: course.price, status: paymentStatus });
                await auditLogModel.create(`Checkout curso ${courseId} por ${user.id}`);
                return newEnrollmentId;
            });

            return { enrollmentId };
        },
    };
}

module.exports = { createCheckoutService };
