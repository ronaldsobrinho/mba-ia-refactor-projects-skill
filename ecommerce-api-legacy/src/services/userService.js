const { AppError } = require('../middlewares/errorHandler');

module.exports = function createUserService({ db, userModel, enrollmentModel, paymentModel }) {
    return {
        async deleteUser(id) {
            await db.transaction(async (tx) => {
                const user = await userModel.findById(id, tx);
                if (!user) throw new AppError('Usuário não encontrado', 404);

                const enrollments = await enrollmentModel.findIdsByUserId(id, tx);
                const enrollmentIds = enrollments.map((enrollment) => enrollment.id);
                await paymentModel.deleteByEnrollmentIds(enrollmentIds, tx);
                await enrollmentModel.deleteByUserId(id, tx);
                await userModel.delete(id, tx);
            });
        },
    };
};
