function createUserController({ userModel, enrollmentModel, paymentModel, runInTransaction }) {
    return async function deleteUser(req, res) {
        const { id } = req.params;

        await runInTransaction(async () => {
            await paymentModel.deleteByUserEnrollments(id);
            await enrollmentModel.deleteByUserId(id);
            await userModel.deleteById(id);
        });

        res.send('Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.');
    };
}

module.exports = { createUserController };
